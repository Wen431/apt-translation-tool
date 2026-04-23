#!/usr/bin/env python3
"""
NLLB CSV 翻译脚本
对 CSV 中的 subject / content 字段进行翻译，翻译后追加在原文后，用 ----<翻译>--- 分隔。
支持超大文件（20GB+），逐行流式处理，内存占用极低。
支持断点续翻，Ctrl+C 中断后再次运行可从上次位置继续。

用法:
  python3 translate_csv.py                             # 翻译当前目录所有 csv
  python3 translate_csv.py  某文件.csv                  # 翻译指定文件
  python3 translate_csv.py  某文件.csv --batch 16       # 调大批次加速
"""
import csv
import sys
import os
import time
import glob
import argparse

# 设置编码为UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# 解除 csv 字段大小限制
_max = sys.maxsize
while True:
    try:
        csv.field_size_limit(_max)
        break
    except OverflowError:
        _max = int(_max / 10)

from nllb_translator import NLLBTranslator

# ============ 配置 ============
SEPARATOR = "----<翻译>---"
DEFAULT_BATCH = 256        # 每批发送给 API 的行数（优化为256大幅提升速度）
PROGRESS_SAVE = 100        # 每 N 行保存一次断点（减少IO操作）
TIMESTAMP_COL = "@timestamp"
CONTENT_MAX = 1200        # content 超过此长度截断后翻译（优化长度限制）
# ===============================


def fmt_size(nbytes):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} PB"


def fmt_time(seconds):
    if seconds < 60:
        return f"{seconds:.0f}s"
    m, s = divmod(int(seconds), 60)
    if m < 60:
        return f"{m}分{s}秒"
    h, m = divmod(m, 60)
    return f"{h}时{m}分{s}秒"


def detect_lang(text, langid_hint=""):
    """判断翻译方向。如果不翻译，返回 (None, None)
    优化：更准确地识别中文内容并跳过翻译
    """
    if langid_hint == "zh":
        return None, None
    if not text:
        return None, None
    
    sample_text = text[:200]
    if not sample_text:
        return None, None
    
    chinese_chars = 0
    for c in sample_text:
        if "\u4e00" <= c <= "\u9fff" or "\u3400" <= c <= "\u4dbf":
            chinese_chars += 1
    
    sample_len = len(sample_text)
    chinese_ratio = chinese_chars / max(sample_len, 1)
    
    if chinese_ratio > 0.15:
        return None, None
    
    if chinese_ratio > 0.05:
        chinese_patterns = ['的', '了', '是', '在', '我', '你', '他', '她', '它', '我们', '你们', 
                           '这个', '那个', '可以', '需要', '如果', '因为', '所以', '但是', '或者',
                           '得', '地', '着', '过', '被', '把', '让', '使', '由',
                           '和', '与', '或', '不', '有', '没', '会', '能', '要', '就', '都', '也']
        if any(p in sample_text for p in chinese_patterns):
            return None, None

    return "eng_Latn", "zho_Hans"


def batch_translate(translator, texts, hints):
    """用 mixed-batch 接口翻译一批文本，自动检测语言方向。
    texts 和 hints (langid) 长度必须一致。
    返回翻译结果列表（与 texts 等长）。
    """
    items = []
    idx_map = []  # 记录需要翻译的原始下标

    for i, (text, hint) in enumerate(zip(texts, hints)):
        t = (text or "").strip()
        if not t:
            continue
        src, tgt = detect_lang(t, hint)
        if src is None:
            continue
        # content 截断翻译
        if len(t) > CONTENT_MAX:
            t = t[:CONTENT_MAX]
        items.append({"text": t, "source_lang": src, "target_lang": tgt})
        idx_map.append(i)

    if not items:
        return [""] * len(texts)

    raw = translator.translate_mixed_batch(items)

    # 解析结果
    translated = [""] * len(texts)
    for j, r in enumerate(raw):
        orig_idx = idx_map[j]
        if isinstance(r, dict):
            translated[orig_idx] = r.get("translated_text", r.get("text", ""))
        else:
            translated[orig_idx] = str(r) if r else ""

    return translated


class TrackingReader:
    """包装文件对象，追踪已读取字节数（避免 csv reader 禁用 tell() 的问题）。"""
    def __init__(self, f):
        self._f = f
        self.bytes_read = 0

    def __iter__(self):
        return self

    def __next__(self):
        line = self._f.__next__()
        self.bytes_read += len(line.encode("utf-8", errors="replace"))
        return line

    def readline(self):
        line = self._f.readline()
        self.bytes_read += len(line.encode("utf-8", errors="replace"))
        return line


def process_csv(csv_path, translator, batch_size):
    """流式处理单个 CSV 文件。"""
    file_size = os.path.getsize(csv_path)
    base_name = os.path.basename(csv_path)
    name_no_ext = os.path.splitext(base_name)[0]

    print(f"\n  File: {base_name}")
    print(f"  Size: {fmt_size(file_size)}")

    # 输出文件、断点文件
    temp_out = csv_path + ".translating"
    progress_file = csv_path + ".progress"

    # 断点续翻
    done_rows = 0
    if os.path.exists(progress_file):
        try:
            done_rows = int(open(progress_file).read().strip())
            print(f"  ♻️  检测到断点，从第 {done_rows + 1} 行续翻")
        except:
            done_rows = 0

    min_date, max_date = "9999-99-99", "0000-00-00"
    row_count = 0
    translated_rows = 0
    start_time = time.time()

    f_out = None
    try:
        with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as raw_f:
            tracker = TrackingReader(raw_f)
            reader = csv.DictReader(tracker)
            if not reader.fieldnames:
                print("  ERROR: Cannot read CSV header!")
                return None

            fieldnames = list(reader.fieldnames)
            has_subject = "subject" in fieldnames
            has_content = "content" in fieldnames
            has_langid = "langid" in fieldnames

            if not has_subject and not has_content:
                print("  WARNING: CSV has no subject or content field, skipping.")
                return None

            write_mode = "a" if done_rows > 0 else "w"
            f_out = open(temp_out, write_mode, encoding="utf-8-sig", newline="",
                         buffering=8 * 1024 * 1024)
            writer = csv.DictWriter(f_out, fieldnames=fieldnames, extrasaction="ignore")

            if done_rows == 0:
                writer.writeheader()

            # 攒批缓冲
            batch_rows = []
            batch_subjects = []
            batch_contents = []
            batch_hints = []

            def flush_batch():
                nonlocal translated_rows
                if not batch_rows:
                    return

                # 批量翻译 subject
                if has_subject:
                    trans_subj = batch_translate(translator, batch_subjects, batch_hints)
                else:
                    trans_subj = [""] * len(batch_rows)

                # 批量翻译 content
                if has_content:
                    trans_cont = batch_translate(translator, batch_contents, batch_hints)
                else:
                    trans_cont = [""] * len(batch_rows)

                for i, row in enumerate(batch_rows):
                    if has_subject and batch_subjects[i].strip() and trans_subj[i].strip():
                        row["subject"] = f"{row['subject']}{SEPARATOR}{trans_subj[i]}"
                    if has_content and batch_contents[i].strip() and trans_cont[i].strip():
                        row["content"] = f"{row['content']}{SEPARATOR}{trans_cont[i]}"
                    writer.writerow(row)
                    translated_rows += 1

                batch_rows.clear()
                batch_subjects.clear()
                batch_contents.clear()
                batch_hints.clear()

            for row in reader:
                row_count += 1

                # 日期范围
                raw_time = (row.get(TIMESTAMP_COL, "") or "").strip()
                if len(raw_time) >= 10:
                    d = raw_time[:10]
                    if d < min_date: min_date = d
                    if d > max_date: max_date = d

                # 跳过已处理行（断点续翻）
                if row_count <= done_rows:
                    continue

                langid = (row.get("langid", "") or "").strip() if has_langid else ""
                batch_rows.append(dict(row))
                batch_subjects.append((row.get("subject", "") or "").strip() if has_subject else "")
                batch_contents.append((row.get("content", "") or "").strip() if has_content else "")
                batch_hints.append(langid)

                if len(batch_rows) >= batch_size:
                    flush_batch()

                # 进度显示
                if row_count % PROGRESS_SAVE == 0:
                    elapsed = time.time() - start_time
                    speed = (row_count - done_rows) / elapsed if elapsed > 0 else 0
                    pct_est = min(tracker.bytes_read / file_size, 1.0) if file_size > 0 else 0
                    remaining = (elapsed / pct_est * (1 - pct_est)) if pct_est > 0.001 else 0

                    bar_w = 30
                    filled = int(bar_w * pct_est)
                    bar = "█" * filled + "░" * (bar_w - filled)
                    sys.stdout.write(
                        f"\r  翻译中 |{bar}| {row_count:,}行 "
                        f"({pct_est*100:.1f}%) "
                        f"{speed:.1f}行/s "
                        f"剩余≈{fmt_time(remaining)}  "
                    )
                    sys.stdout.flush()

                    with open(progress_file, "w") as pf:
                        pf.write(str(row_count))

                # 定期 flush（减少频率提高性能）
                if row_count % 1000 == 0:
                    f_out.flush()

            # 剩余不满一批的
            flush_batch()
            f_out.flush()
            f_out.close()
            f_out = None

    except KeyboardInterrupt:
        print(f"\n\n  PAUSED: User interrupted! Progress saved (processed {row_count:,} rows)")
        print(f"  TIP: Run script again to continue from breakpoint.")
        with open(progress_file, "w") as pf:
            pf.write(str(row_count))
        if f_out:
            try:
                f_out.close()
            except:
                pass
        sys.exit(0)

    # 完成 → 清理断点
    if os.path.exists(progress_file):
        os.remove(progress_file)

    elapsed = time.time() - start_time
    bar = "█" * 30
    sys.stdout.write(f"\r  翻译中 |{bar}| {row_count:,}行 (100%) 耗时 {fmt_time(elapsed)}         \n")
    sys.stdout.flush()

    # 重命名 → 带日期
    if min_date != "9999-99-99" and max_date != "0000-00-00":
        try:
            date_tag = f"{min_date[5:7]}{min_date[8:10]}至{max_date[5:7]}{max_date[8:10]}"
        except:
            date_tag = "日期异常"
    else:
        date_tag = "无日期"

    final_name = f"{date_tag}_翻译_{name_no_ext}.csv"
    final_path = os.path.join(os.path.dirname(csv_path), final_name)

    if os.path.exists(final_path):
        ts = time.strftime("%H%M%S")
        final_name = f"{date_tag}_翻译_{name_no_ext}_{ts}.csv"
        final_path = os.path.join(os.path.dirname(csv_path), final_name)

    os.rename(temp_out, final_path)

    speed = (row_count - done_rows) / elapsed if elapsed > 0 else 0
    print(f"\n  SUCCESS: Translation completed!")
    print(f"     Total rows: {row_count:,}")
    print(f"     Translated rows: {translated_rows:,}")
    print(f"     Time: {fmt_time(elapsed)}")
    print(f"     Speed: {speed:.1f} rows/s")
    print(f"     Date range: {min_date} ~ {max_date}")
    print(f"     Output: {final_name}")

    return final_path


def main():
    parser = argparse.ArgumentParser(description="NLLB CSV 翻译工具")
    parser.add_argument("files", nargs="*", help="要翻译的 CSV 文件 (不指定则处理当前目录所有 .csv)")
    parser.add_argument("--api", default=None, help="NLLB API 地址")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH, help=f"批次大小 (默认 {DEFAULT_BATCH})")
    args = parser.parse_args()

    print()
    print("╔══════════════════════════════════════════════╗")
    print("║   🌐 NLLB CSV 翻译工具                       ║")
    print("║   翻译 subject + content → 追加翻译           ║")
    print("║   支持超大文件 (20GB+) & 断点续翻 (Ctrl+C)    ║")
    print("╚══════════════════════════════════════════════╝")
    print()

    # 收集 CSV 文件
    if args.files:
        csv_files = [os.path.abspath(f) for f in args.files]
    else:
        all_csv = sorted(glob.glob(os.path.join(os.getcwd(), "*.csv")))
        # 排除已翻译的
        csv_files = [f for f in all_csv if "_翻译_" not in os.path.basename(f)]

    if not csv_files:
        print("  ERROR: No CSV files found!")
        print("  Usage: python3 translate_csv.py [file1.csv ...]")
        sys.exit(1)

    print(f"  Found {len(csv_files)} CSV files:")
    for f in csv_files:
        print(f"     - {os.path.basename(f)} ({fmt_size(os.path.getsize(f))})")
    print()

    # 初始化翻译器
    print("━━━ 初始化翻译器 ━━━")
    api_url = args.api or "http://localhost:8001"
    translator = NLLBTranslator(api_url=api_url)

    print("  Checking API...", end="", flush=True)
    if translator.check_health():
        print(" SUCCESS: Connected!")
    else:
        print(" ERROR: Cannot connect!")
        print(f"  Please ensure NLLB Docker service is running: {api_url}")
        sys.exit(1)

    print(f"  批次大小: {args.batch}")
    print()

    # 处理
    total_start = time.time()
    results = []

    for idx, csv_file in enumerate(csv_files):
        print(f"━━━ [{idx+1}/{len(csv_files)}] 处理文件 ━━━")
        result = process_csv(csv_file, translator, args.batch)
        if result:
            results.append(result)
        print()

    # 总结
    total_elapsed = time.time() - total_start
    print("=" * 40)
    print(f"  ALL COMPLETED!")
    print(f"  Processed: {len(results)}/{len(csv_files)} files")
    print(f"  Total time: {fmt_time(total_elapsed)}")
    print("=" * 40)
    for r in results:
        n = os.path.basename(r)
        print(f"  - {n}")
    print("=" * 40)
    print()


if __name__ == "__main__":
    main()
