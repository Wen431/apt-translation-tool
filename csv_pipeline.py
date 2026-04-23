#!/usr/bin/env python3
"""
CSV 数据处理统一管线 — 交互式 CLI
方向键导航选择配置，然后自动执行处理。
"""
import csv
import os
import sys
import glob
import time
import argparse

# 设置编码为UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import questionary
from questionary import Style

from subscription_filter import (
    pass1_scan, pass1_5_ai_judge, check_rules,
    extract_domain, CLUSTER_THRESHOLD, LONG_SENDER_THRESHOLD
)
from translate_csv import batch_translate, fmt_time, detect_lang
# ================= 配置 =================

ALL_COLUMNS = ['sender', 'rcpt', 'subject', 'content', '@timestamp']
DEFAULT_COLUMNS = ALL_COLUMNS[:]
TIMESTAMP_COL = '@timestamp'
TRANSLATE_SEPARATOR = '----<翻译>---'
SPLIT_SIZE_MB = 500
TRANSLATE_BATCH_SIZE = 5000
# =========================================

# 解除 csv 字段大小限制
max_int = sys.maxsize
while True:
    try:
        csv.field_size_limit(max_int)
        break
    except OverflowError:
        max_int = int(max_int / 10)

# questionary 样式
STYLE = Style([
    ('qmark', 'fg:cyan bold'),
    ('question', 'fg:white bold'),
    ('answer', 'fg:green bold'),
    ('pointer', 'fg:cyan bold'),
    ('highlighted', 'fg:cyan bold'),
    ('selected', 'fg:green'),
])


# ====================== 交互式向导 ======================
def run_wizard():
    """交互式向导，返回用户配置字典。"""
    print()
    print("╔══════════════════════════════════════╗")
    print("║    📋 CSV 数据处理管线 - 配置向导    ║")
    print("╚══════════════════════════════════════╝")
    print()

    # 输入目录
    input_dir = questionary.path(
        "📂 CSV 文件所在目录 (回车默认当前目录):",
        default=".",
        only_directories=True,
        style=STYLE,
    ).ask()
    if input_dir is None:
        sys.exit(0)
    input_dir = os.path.abspath(input_dir)

    csv_count = len(glob.glob(os.path.join(input_dir, "*.csv")))
    if csv_count == 0:
        print(f"ERROR: No CSV files found in {input_dir}!")
        sys.exit(1)
    print(f"  Found {csv_count} CSV files\n")

    # 1. 字段选择
    print("━━━ 1/5 字段选择 ━━━")
    columns = questionary.checkbox(
        "选择要提取的字段 (空格选中/取消, 回车确认):",
        choices=[
            questionary.Choice(col, checked=True) for col in ALL_COLUMNS
        ],
        style=STYLE,
    ).ask()
    if columns is None:
        sys.exit(0)
    if not columns:
        columns = DEFAULT_COLUMNS[:]
    print()

    # 2. 订阅过滤设置
    print("━━━ 2/5 订阅过滤设置 ━━━")
    use_cluster = questionary.confirm("开启高频聚类过滤 (基于域名+主题，需耗费少量 AI 判定)?", default=True, style=STYLE).ask()
    use_long_sender = questionary.confirm("开启超长发件人过滤 (>=40字符)?", default=True, style=STYLE).ask()
    use_rules = questionary.confirm("启用“规则库”过滤 (退订、营销等关键词)?", default=False, style=STYLE).ask()
    print()

    # 3. 正文裁剪
    print("━━━ 3/5 正文裁剪 ━━━")
    trim_choice = questionary.select(
        "content 正文裁剪规则:",
        choices=[
            "不裁剪正文",
            "裁剪为 325 字",
            "自定义字数",
        ],
        style=STYLE,
    ).ask()
    if trim_choice is None:
        sys.exit(0)

    trim_length = 0  # 0 = 不裁剪
    if trim_choice == "裁剪为 325 字":
        trim_length = 325
    elif trim_choice == "自定义字数":
        custom = questionary.text(
            "请输入裁剪字数:",
            validate=lambda x: x.isdigit() and int(x) > 0,
            style=STYLE,
        ).ask()
        if custom is None:
            sys.exit(0)
        trim_length = int(custom)
    print()

    # 4. 翻译设置
    print("━━━ 4/6 翻译设置 ━━━")
    translate_mode = questionary.select(
        "翻译方式:",
        choices=[
            "在原字段后追加 (----<翻译>--- 分隔)",
            "新建 _zh 字段",
            "跳过翻译",
        ],
        style=STYLE,
    ).ask()
    if translate_mode is None:
        sys.exit(0)

    backend = None
    if translate_mode != "翻译":
        if translate_mode == "跳过翻译":
            pass
        else:
            backend = questionary.select(
                "翻译后端:",
                choices=[
                    "NLLB 本地翻译 (离线、隐私安全)",
                    "Azure OpenAI (云端加速)",
                ],
                style=STYLE,
            ).ask()
            if backend is None:
                sys.exit(0)
            backend = "nllb" if "NLLB" in backend else "azure"
    print()

    # 5. 文件切割设置
    print("━━━ 5/6 文件切割设置 ━━━")
    do_split = questionary.confirm(f"是否切割超大文件 (大于 {SPLIT_SIZE_MB}MB)?", default=True, style=STYLE).ask()
    print()

    # 6. 确认
    print("━━━ 6/6 确认配置 ━━━")
    trim_desc = "不裁剪" if trim_length == 0 else f"{trim_length} 字"
    trans_desc = "跳过" if translate_mode == "跳过翻译" else (
        f"{'原字段追加' if '追加' in translate_mode else '新建列'} | {backend}"
    )
    filter_desc = []
    if use_cluster: filter_desc.append("聚类")
    if use_long_sender: filter_desc.append("超长发件人")
    if use_rules: filter_desc.append("规则库")
    filter_str = ", ".join(filter_desc) if filter_desc else "全部关闭"

    print(f"  字段:  {', '.join(columns)}")
    print(f"  过滤:  {filter_str}")
    print(f"  裁剪:  {trim_desc}")
    print(f"  翻译:  {trans_desc}")
    print(f"  切割:  {'是' if do_split else '否'}")
    print()

    confirm = questionary.confirm("确认开始处理?", default=True, style=STYLE).ask()
    if not confirm:
        print("已取消。")
        sys.exit(0)

    return {
        "input_dir": input_dir,
        "columns": columns,
        "trim_length": trim_length,
        "translate_mode": translate_mode,
        "backend": backend,
        "use_cluster": use_cluster,
        "use_long_sender": use_long_sender,
        "use_rules": use_rules,
        "do_split": do_split,
    }


# ====================== Step 1: 切割 ======================
def step_split(input_dir, output_dir, do_split=True, file_paths=None, progress_callback=None):
    """将超大 CSV 切割为 ≤500MB 的分块。"""
    def log(msg, progress=None, inplace=False):
        if progress_callback:
            progress_callback(msg, progress=progress, inplace=inplace)
        else:
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)

    if file_paths:
        csv_files = [f for f in file_paths if f.lower().endswith(".csv") and os.path.exists(f)]
    else:
        csv_files = glob.glob(os.path.join(input_dir, "*.csv"))
    if not csv_files:
        return []

    if not do_split:
        log("  用户选择不切割，跳过。", progress=0.1)
        return csv_files

    big_files = [f for f in csv_files if os.path.getsize(f) > SPLIT_SIZE_MB * 1024 * 1024]
    if not big_files:
        log(f"  所有文件均 <{SPLIT_SIZE_MB}MB，跳过切割。", progress=0.1)
        return csv_files

    os.makedirs(output_dir, exist_ok=True)
    max_bytes = SPLIT_SIZE_MB * 1024 * 1024
    result_files = [f for f in csv_files if f not in big_files]

    for file_idx, big_file in enumerate(big_files):
        total_size = os.path.getsize(big_file)
        size_gb = total_size / (1024 ** 3)
        base = os.path.splitext(os.path.basename(big_file))[0]
        log(f"  ✂️  切割: {os.path.basename(big_file)} ({size_gb:.2f} GB)")

        file_count, current_size, total_processed, out_f = 1, 0, 0, None
        start = time.time()
        last_log_time = 0

        try:
            with open(big_file, 'r', encoding='utf-8-sig', errors='replace') as in_f:
                header = in_f.readline()
                if not header:
                    continue
                header_bytes = len(header.encode('utf-8'))
                for line in in_f:
                    line_bytes = len(line.encode('utf-8'))
                    total_processed += line_bytes
                    
                    if out_f is None or (current_size + line_bytes) > max_bytes:
                        if out_f:
                            out_f.close()
                        out_name = f"{base}_part{file_count:03d}.csv"
                        out_path = os.path.join(output_dir, out_name)
                        out_f = open(out_path, 'w', encoding='utf-8-sig', newline='')
                        out_f.write(header)
                        current_size = header_bytes
                        result_files.append(out_path)
                        log(f"    📂 {out_name}")
                        file_count += 1
                    
                    out_f.write(line)
                    current_size += line_bytes
                    
                    # 实时进度显示 (每 0.5 秒或每 10MB 更新一次)
                    now = time.time()
                    if now - last_log_time > 0.5:
                        progress = (file_idx + (total_processed / total_size)) / len(big_files) * 0.2
                        processed_mb = total_processed / 1024 / 1024
                        log(f"    ⏳ 已处理: {processed_mb:.1f} MB / {total_size/1024/1024:.1f} MB", progress=progress, inplace=True)
                        last_log_time = now

        finally:
            if out_f:
                out_f.close()

        log(f"    [完成] 切出 {file_count - 1} 个分块 ({time.time() - start:.1f}s)", progress=0.2)

    return result_files


# ====================== Step 2+3: 提取 + 过滤 ======================
def step_extract_and_filter(csv_files, output_dir, config, translator=None, progress_callback=None):
    """提取字段 + 裁剪 + 过滤订阅邮件。返回 (result_files, report_data)。"""
    def log(msg, progress=None, inplace=False):
        if progress_callback:
            progress_callback(msg, progress=progress, inplace=inplace)
        else:
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)

    os.makedirs(output_dir, exist_ok=True)
    columns = config["columns"]
    trim_length = config["trim_length"]

    use_cluster = config.get("use_cluster", True)
    use_long_sender = config.get("use_long_sender", True)
    use_rules = config.get("use_rules", False)

    # Pass 1: 全局扫描统计 (仅在开启相关过滤时需要)
    all_cluster_counts = {}
    all_long_senders = set()
    total_scan = 0
    high_freq_count = 0

    if use_cluster or use_long_sender:
        log("\n  Pass 1: Scanning statistics...", progress=0.25)
        for fp_idx, fp in enumerate(csv_files):
            cc, ls, tr = pass1_scan(fp)
            for k, v in cc.items():
                all_cluster_counts[k] = all_cluster_counts.get(k, 0) + v
            all_long_senders.update(ls)
            total_scan += tr
            log(f"    扫描中: {os.path.basename(fp)} ({tr:,} 行)", progress=0.25 + (fp_idx/len(csv_files)*0.1), inplace=True)

        high_freq_count = sum(1 for v in all_cluster_counts.values() if v > CLUSTER_THRESHOLD)
        log(f"  统计完成: {total_scan:,} 行, {high_freq_count} 个高频聚类组, {len(all_long_senders)} 个超长发件人", progress=0.35)
    else:
        log("\n  ⏭️ 已关闭聚类和超长发件人过滤，跳过 Pass 1 扫描...", progress=0.35)

    # Pass 1.5: AI 判定高频聚类
    ai_filter_set = set()
    if config.get("use_cluster", True):
        if translator and hasattr(translator, 'chat') and high_freq_count > 0:
            log("\n  🤖 Pass 1.5: AI 判定高频聚类...", progress=0.4)
            ai_filter_set = pass1_5_ai_judge(all_cluster_counts, translator)
        elif high_freq_count > 0:
            # 无 AI 可用时的兜底：超高频直接过滤
            ai_filter_set = {k for k, v in all_cluster_counts.items() if v > CLUSTER_THRESHOLD * 5}
            log(f"  WARNING: No AI backend, using high threshold fallback: {len(ai_filter_set)} clusters", progress=0.45)

    # Pass 2: 流式提取 + 过滤
    log("\n  📝 Pass 2: 提取 + 过滤...", progress=0.5)
    result_files = []
    report = {
        "total": 0, "kept": 0,
        "filtered_cluster": 0, "filtered_long_sender": 0, "filtered_rules": 0,
        "top_clusters": [],
    }

    # 记录 Top 被过滤聚类
    sorted_clusters = sorted(
        [(k, v) for k, v in all_cluster_counts.items() if k in ai_filter_set],
        key=lambda x: x[1], reverse=True
    )
    report["top_clusters"] = sorted_clusters[:10]

    for file_idx, file_path in enumerate(csv_files):
        file_name = os.path.basename(file_path)
        log(f"\n  [{file_idx + 1}/{len(csv_files)}] {file_name}")

        temp_path = os.path.join(output_dir, f"temp_{file_name}")
        filtered_path = os.path.join(output_dir, f"filtered_{file_name}")
        min_date, max_date = "9999-99-99", "0000-00-00"
        valid_date_found = False
        row_count, filter_count = 0, 0
        start = time.time()
        last_log_time = 0

        try:
            with open(file_path, 'r', encoding='utf-8-sig', errors='replace') as f_in, \
                 open(temp_path, 'w', encoding='utf-8-sig', newline='', buffering=1024*1024) as f_out, \
                 open(filtered_path, 'w', encoding='utf-8-sig', newline='') as f_flt:

                reader = csv.DictReader(f_in)
                if not reader.fieldnames:
                    continue

                writer = csv.DictWriter(f_out, fieldnames=columns, extrasaction='ignore')
                writer.writeheader()

                flt_fields = columns + ['filter_reason']
                flt_writer = csv.DictWriter(f_flt, fieldnames=flt_fields, extrasaction='ignore')
                flt_writer.writeheader()

                for row in reader:
                    # 时间范围
                    raw_time = (row.get(TIMESTAMP_COL, "") or "").strip()
                    if len(raw_time) >= 10:
                        d = raw_time[:10]
                        if d < min_date: min_date = d
                        if d > max_date: max_date = d
                        valid_date_found = True

                    clean_row = {col: (row.get(col, "") or "") for col in columns}

                    # 裁剪正文
                    if trim_length > 0 and 'content' in clean_row:
                        content = clean_row['content']
                        if len(content) > trim_length:
                            clean_row['content'] = content[:trim_length] + "..."

                    sender = (row.get('sender', '') or '').strip()
                    subject = (row.get('subject', '') or '').strip()
                    content = (row.get('content', '') or '').strip()
                    domain = extract_domain(sender)
                    reason = ""

                    # 过滤层1: 高频聚类 (AI 判定)
                    if use_cluster and not reason and (domain, subject) in ai_filter_set:
                        reason = f"聚类:{domain}|{subject[:30]}"
                        report["filtered_cluster"] += 1

                    # 过滤层2: 超长发件人
                    if use_long_sender and not reason and sender in all_long_senders:
                        reason = f"超长发件人:{len(sender)}字符"
                        report["filtered_long_sender"] += 1

                    # 过滤层3: 规则兜底
                    if use_rules and not reason:
                        reason = check_rules(sender, subject, content)
                        if reason:
                            report["filtered_rules"] += 1

                    if reason:
                        clean_row['filter_reason'] = reason
                        flt_writer.writerow(clean_row)
                        filter_count += 1
                    else:
                        writer.writerow(clean_row)

                    row_count += 1
                    
                    # 实时进度 (每 0.5 秒或每 10,000 行更新一次)
                    now = time.time()
                    if now - last_log_time > 0.5 or row_count % 10000 == 0:
                        progress = 0.5 + (file_idx / len(csv_files) * 0.25)
                        log(f"    ⏳ 处理中: {row_count:,} 行 (过滤 {filter_count:,})", progress=progress, inplace=True)
                        last_log_time = now

        except Exception as e:
            log(f"\n    ERROR: {e}")
            # 保留已处理的文件，不删除
            pass

        report["total"] += row_count
        report["kept"] += (row_count - filter_count)

        # 重命名
        if valid_date_found and min_date != "9999-99-99":
            try:
                new_name = f"{min_date[5:7]}{min_date[8:10]}至{max_date[5:7]}{max_date[8:10]}_{file_name}"
            except:
                new_name = f"日期解析失败_{file_name}"
        else:
            new_name = f"未找到日期_{file_name}"

        final_path = os.path.join(output_dir, new_name)
        if os.path.exists(final_path): os.remove(final_path)
        if os.path.exists(temp_path):
            os.rename(temp_path, final_path)
            result_files.append(final_path)

        kept = row_count - filter_count
        pct = (filter_count / row_count * 100) if row_count else 0
        log(f"\n    [完成] {row_count:,} 行 → 保留 {kept:,} / 过滤 {filter_count:,} ({pct:.1f}%)  {time.time() - start:.1f}s", progress=0.75)
        log(f"    📂 {new_name}")

    return result_files, report


# ====================== Step 4: 翻译 ======================
def step_translate(csv_files, output_dir, config, translator, total_rows_hint=0, progress_callback=None):
    """翻译 subject + content，支持批量和进度条。"""
    def log(msg, progress=None, inplace=False):
        if progress_callback:
            progress_callback(msg, progress=progress, inplace=inplace)
        else:
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)

    os.makedirs(output_dir, exist_ok=True)
    columns = config["columns"]
    translate_cols = [c in columns for c in ['subject', 'content']]
    has_subject, has_content = translate_cols
    has_langid = "langid" in columns
    
    append_mode = "追加" in config["translate_mode"]
    
    if append_mode:
        out_fields = columns
    else:
        out_fields = columns[:]
        for col in ['subject', 'content']:
            if col in columns:
                idx = out_fields.index(col) + 1
                out_fields.insert(idx, col + '_zh')

    batch_size = TRANSLATE_BATCH_SIZE
    total_translated_rows = 0

    for file_idx, file_path in enumerate(csv_files):
        file_name = os.path.basename(file_path)
        out_path = os.path.join(output_dir, file_name)
        progress_path = out_path + ".progress"

        done_rows = 0
        if os.path.exists(progress_path):
            try:
                done_rows = int(open(progress_path).read().strip())
            except:
                done_rows = 0

        log(f"\n  [{file_idx + 1}/{len(csv_files)}] 翻译: {file_name}")
        if done_rows > 0:
            log(f"    ♻️  续翻: 跳过前 {done_rows} 行")
            # 立即打印一行，表示正在继续处理
            log(f"    ⏳ 正在扫描文件并继续翻译... (0.0%)", progress=0.75, inplace=True)

        row_count = 0
        local_translated = 0
        start_time = time.time()
        last_log_time = 0

        try:
            with open(file_path, 'r', encoding='utf-8-sig', errors='replace') as f_in, \
                 open(out_path, 'a' if done_rows > 0 else 'w', encoding='utf-8-sig', newline='', buffering=1024*1024) as f_out:

                reader = csv.DictReader(f_in)
                writer = csv.DictWriter(f_out, fieldnames=out_fields, extrasaction='ignore')
                if done_rows == 0:
                    writer.writeheader()

                batch_rows = []
                batch_subs = []
                batch_conts = []
                batch_hints = []

                def flush_translate_batch():
                    nonlocal local_translated
                    if not batch_rows: return
                    
                    all_texts = batch_subs + batch_conts
                    all_hints = batch_hints + batch_hints
                    
                    if any(t.strip() for t in all_texts):
                        all_translated = batch_translate(translator, all_texts, all_hints)
                    else:
                        all_translated = [""] * len(all_texts)
                    
                    n = len(batch_rows)
                    trans_subs = all_translated[:n]
                    trans_conts = all_translated[n:]
                        
                    for i, row in enumerate(batch_rows):
                        if append_mode:
                            if has_subject and batch_subs[i] and trans_subs[i]:
                                row['subject'] = f"{row['subject']}{TRANSLATE_SEPARATOR}{trans_subs[i]}"
                            if has_content and batch_conts[i] and trans_conts[i]:
                                row['content'] = f"{row['content']}{TRANSLATE_SEPARATOR}{trans_conts[i]}"
                        else:
                            if has_subject: row['subject_zh'] = trans_subs[i]
                            if has_content: row['content_zh'] = trans_conts[i]
                        writer.writerow(row)
                        local_translated += 1
                        
                    batch_rows.clear()
                    batch_subs.clear()
                    batch_conts.clear()
                    batch_hints.clear()

                for row in reader:
                    row_count += 1
                    if row_count <= done_rows:
                        continue

                    batch_rows.append(row)
                    batch_subs.append(row.get('subject', '').strip() if has_subject else "")
                    batch_conts.append(row.get('content', '').strip() if has_content else "")
                    batch_hints.append(row.get('langid', '').strip() if has_langid else "")

                    if len(batch_rows) >= batch_size:
                        flush_translate_batch()
                        
                        # 进度显示
                        elapsed = time.time() - start_time
                        speed = (row_count - done_rows) / elapsed if elapsed > 0 else 0
                        
                        # 优先使用 hint 的总行数，否则使用一个较大的估计值
                        total_ref = total_rows_hint or (row_count + 1000)
                        pct = min(row_count / total_ref, 0.999) if total_ref > 0 else 0
                        
                        progress = 0.75 + (pct * 0.24)
                        log(
                            f"    翻译中: {row_count:,} 行 "
                            f"({pct*100:.1f}%) "
                            f"{speed:.1f} 行/s "
                            f"已耗时 {fmt_time(elapsed)}",
                            progress=progress,
                            inplace=True
                        )

                        if row_count % 200 == 0:
                            with open(progress_path, 'w') as pf:
                                pf.write(str(row_count))

                flush_translate_batch()

        except KeyboardInterrupt:
            log(f"\n\n    ⏸️  中断！进度已保存 ({row_count:,} 行)，再次运行可续翻。", progress=progress)
            with open(progress_path, 'w') as pf:
                pf.write(str(row_count))
            sys.exit(0)
        except Exception as e:
            log(f"\n    ERROR: Translation error: {e}", progress=progress)
            with open(progress_path, 'w') as pf:
                pf.write(str(row_count))
            continue

        if os.path.exists(progress_path):
            os.remove(progress_path)

        total_translated_rows += local_translated
        elapsed = time.time() - start_time
        log(f"\n    [完成] 翻译完成 {row_count:,} 行 (耗时 {fmt_time(elapsed)})", progress=1.0)

    return total_translated_rows


# ====================== 报告 ======================
def print_report(report, config, total_time, translated_count=0, progress_callback=None):
    """打印处理报告。"""
    def log(msg, progress=None):
        if progress_callback:
            progress_callback(msg, progress=progress)
        else:
            print(msg)

    total = report["total"]
    kept = report["kept"]
    filtered = total - kept
    fc = report["filtered_cluster"]
    fl = report["filtered_long_sender"]
    fr = report["filtered_rules"]

    trim_desc = "不裁剪" if config["trim_length"] == 0 else f"{config['trim_length']} 字"
    trans_desc = "跳过" if config["translate_mode"] == "跳过翻译" else (
        f"{config['backend']} | {'原字段追加' if '追加' in config['translate_mode'] else '新建列'}"
    )

    use_cluster = config.get("use_cluster", True)
    use_long_sender = config.get("use_long_sender", True)
    use_rules = config.get("use_rules", False)

    log("", progress=1.0)
    log("=" * 46)
    log("              Processing Report                    ")
    log("=" * 46)
    log(f"  Total rows:     {total:>10,}")
    log(f"  Kept:           {kept:>10,} ({kept/total*100 if total else 0:>5.1f}%)")
    log(f"  Filtered:       {filtered:>10,} ({filtered/total*100 if total else 0:>5.1f}%)")
    
    # 过滤器细项
    log("-" * 46)
    log(f"    - High freq clusters:  {fc:>10,}{' (enabled)' if use_cluster else ' (disabled)'}")
    log(f"    - Long senders:       {fl:>10,}{' (enabled)' if use_long_sender else ' (disabled)'}")
    log(f"    - Rules:              {fr:>10,}{' (enabled)' if use_rules else ' (disabled)'}")
    log("-" * 46)
    
    log(f"  Trimming:          {trim_desc:<20}")
    log(f"  Translation:       {trans_desc:<20}")
    if translated_count:
        log(f"  Translated rows:   {translated_count:>10,}")
    mm, ss = divmod(int(total_time), 60)
    log(f"  Time:              {mm:>3} min {ss:>2} sec")
    log("=" * 46)

    top_clusters = report.get("top_clusters", [])
    if top_clusters:
        log("║ Top 被过滤的聚类组:                               ║")
        for (domain, subject), count in top_clusters[:5]:
            line = f"  [{count:>5}] {domain} | {subject[:30]}"
            log(f"║ {line:<48} ║")

    log("╚══════════════════════════════════════════════════╝")


# ====================== 主入口 ======================
def run_pipeline(config, progress_callback=None):
    def log(msg, progress=None, inplace=False):
        if progress_callback:
            progress_callback(msg, progress=progress, inplace=inplace)
        else:
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)

    input_dir = config["input_dir"]
    split_dir = os.path.join(input_dir, "step1_split")
    extract_dir = os.path.join(input_dir, "step2_extracted")
    translate_dir = os.path.join(input_dir, "step3_translated")
    pipeline_start = time.time()

    # 初始化翻译器（过滤 AI 判定和翻译共用）
    translator = None
    if config.get("backend") == "azure":
        from azure_translator import AzureTranslator
        translator = AzureTranslator()
        log("  检查 Azure 连接...", progress=0.01)
        if translator.check_health():
            log(" [OK] Connection successful!")
        else:
            log(" [ERROR] Connection failed! Please check Key or Endpoint.")
    elif config.get("backend") == "nllb":
        from nllb_translator import NLLBTranslator
        translator = NLLBTranslator()
    elif config.get("backend") == "fast":
        from fast_translator import FastTranslator
        translator = FastTranslator()
        log(" [OK] Fast local translator loaded (5000+ rows/s)")

    # Step 1: 切割
    log("\n━━━ Step 1: 切割大文件 ━━━", progress=0.05)
    csv_files = step_split(input_dir, split_dir, config.get("do_split", True), config.get("file_paths"), progress_callback=progress_callback)
    if not csv_files:
        log("ERROR: No CSV files!", progress=1.0)
        return None

    # Step 2+3: 提取 + 过滤
    log("\n━━━ Step 2+3: 提取 + 裁剪 + 过滤订阅邮件 ━━━", progress=0.25)
    extracted_files, report = step_extract_and_filter(csv_files, extract_dir, config, translator, progress_callback=progress_callback)

    # Step 4: 翻译
    translated_count = 0
    if config.get("translate_mode") != "跳过翻译" and translator:
        log(f"\n━━━ Step 4: 翻译 ({config['backend']}) ━━━", progress=0.75)
        total_rows_hint = report.get("kept", 0)
        translated_count = step_translate(extracted_files, translate_dir, config, translator, total_rows_hint=total_rows_hint, progress_callback=progress_callback)
        output_dir = translate_dir
    else:
        output_dir = extract_dir

    # 报告
    total_time = time.time() - pipeline_start
    print_report(report, config, total_time, translated_count, progress_callback=progress_callback)
    log(f"\n📁 输出目录: {output_dir}\n", progress=1.0)
    return output_dir


# ====================== 主入口 ======================
def main():
    parser = argparse.ArgumentParser(description="CSV 数据处理管线")
    parser.add_argument("--no-interactive", action="store_true", help="非交互模式 (使用默认配置)")
    args = parser.parse_args()

    if args.no_interactive:
        config = {
            "input_dir": os.path.abspath("."),
            "columns": DEFAULT_COLUMNS[:],
            "trim_length": 0,
            "translate_mode": "跳过翻译",
            "backend": None,
            "use_cluster": True,
            "use_long_sender": True,
            "use_rules": False,
            "do_split": True,
        }
    else:
        config = run_wizard()

    run_pipeline(config)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 用户已退出。")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n🔥 程序发生严重错误并崩溃: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
        sys.exit(1)
