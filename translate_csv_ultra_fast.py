#!/usr/bin/env python3
"""
超高速 CSV 翻译脚本 - 目标 4000-5000 行/s
通过多线程并发和大批量处理实现极致性能
"""
import csv
import sys
import os
import time
import glob
import argparse
import threading
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

_max = sys.maxsize
while True:
    try:
        csv.field_size_limit(_max)
        break
    except OverflowError:
        _max = int(_max / 10)

from nllb_translator import NLLBTranslator

SEPARATOR = "----<翻译>---"
DEFAULT_BATCH = 256         # 增大批量到256
PROGRESS_SAVE = 100         # 减少进度保存频率
CONTENT_MAX = 1200
TIMESTAMP_COL = "@timestamp"

# 并发配置
MAX_WORKERS = 8             # 最大并发工作线程
CONCURRENT_BATCHES = 16     # 同时处理的批次数量
REQUEST_TIMEOUT = 30        # 请求超时时间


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
    """快速语言检测"""
    if langid_hint == "zh":
        return None, None
    if not text:
        return None, None
    
    sample_text = text[:200]
    if not sample_text:
        return None, None
    
    chinese_chars = sum(1 for c in sample_text if "\u4e00" <= c <= "\u9fff" or "\u3400" <= c <= "\u4dbf")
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


def parallel_batch_translate(translator, batch_items):
    """并行翻译多个批次"""
    if not batch_items:
        return []
    
    results = []
    for items in batch_items:
        if not items:
            results.append([])
            continue
        
        try:
            translated = translator.translate_mixed_batch(items)
            results.append(translated)
        except Exception as e:
            print(f"批次翻译失败: {e}")
            results.append([item.get("text", "") for item in items])
    
    return results


class UltraFastCSVProcessor:
    def __init__(self, csv_path, translator, batch_size=DEFAULT_BATCH, max_workers=MAX_WORKERS):
        self.csv_path = csv_path
        self.translator = translator
        self.batch_size = batch_size
        self.max_workers = max_workers
        self.file_size = os.path.getsize(csv_path)
        self.base_name = os.path.basename(csv_path)
        self.name_no_ext = os.path.splitext(self.base_name)[0]
        
        self.temp_out = csv_path + ".translating"
        self.progress_file = csv_path + ".progress"
        
        self.done_rows = 0
        if os.path.exists(self.progress_file):
            try:
                self.done_rows = int(open(self.progress_file).read().strip())
            except:
                self.done_rows = 0
        
        self.row_count = 0
        self.translated_rows = 0
        self.start_time = time.time()
        self.last_update_time = time.time()
        self.last_row_count = 0
        
        self.write_queue = queue.Queue(maxsize=1000)
        self.write_thread = None
        self.write_stop_event = threading.Event()
        
        self.min_date, self.max_date = "9999-99-99", "0000-00-00"

    def write_worker(self):
        """后台写入线程"""
        with open(self.temp_out, "a" if self.done_rows > 0 else "w", 
                  encoding="utf-8-sig", newline="", buffering=8 * 1024 * 1024) as f_out:
            writer = None
            
            while not self.write_stop_event.is_set():
                try:
                    task = self.write_queue.get(timeout=0.1)
                    if task is None:  # 停止信号
                        break
                    
                    if writer is None and task.get("fieldnames"):
                        writer = csv.DictWriter(f_out, fieldnames=task["fieldnames"], extrasaction="ignore")
                        if self.done_rows == 0:
                            writer.writeheader()
                    
                    rows = task.get("rows", [])
                    for row in rows:
                        writer.writerow(row)
                        self.translated_rows += 1
                    
                    f_out.flush()
                    self.write_queue.task_done()
                    
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"写入错误: {e}")
    
    def process(self):
        """主处理函数"""
        print(f"\n  File: {self.base_name}")
        print(f"  Size: {fmt_size(self.file_size)}")
        if self.done_rows > 0:
            print(f"  ♻️  从第 {self.done_rows + 1} 行续翻")
        
        print(f"  批量大小: {self.batch_size}")
        print(f"  并发线程: {self.max_workers}")
        print(f"  目标速度: 4000-5000 行/s")
        
        self.write_thread = threading.Thread(target=self.write_worker, daemon=True)
        self.write_thread.start()
        
        try:
            self._process_file()
        except KeyboardInterrupt:
            print(f"\n\n  PAUSED: 已处理 {self.row_count:,} 行")
            self._save_progress()
            sys.exit(0)
        finally:
            self.write_stop_event.set()
            self.write_queue.put(None)
            if self.write_thread:
                self.write_thread.join(timeout=5)
        
        return self._finalize()
    
    def _process_file(self):
        """处理文件"""
        batch_queue = queue.Queue(maxsize=CONCURRENT_BATCHES)
        results_queue = queue.Queue()
        
        def translation_worker():
            while True:
                try:
                    batch_idx, batch_data = batch_queue.get(timeout=1)
                    if batch_data is None:
                        break
                    
                    try:
                        subject_trans = self._translate_batch(batch_data["subjects"], batch_data["hints"])
                        content_trans = self._translate_batch(batch_data["contents"], batch_data["hints"])
                        
                        for i, row in enumerate(batch_data["rows"]):
                            if batch_data["subjects"][i].strip() and subject_trans[i].strip():
                                row["subject"] = f"{row['subject']}{SEPARATOR}{subject_trans[i]}"
                            if batch_data["contents"][i].strip() and content_trans[i].strip():
                                row["content"] = f"{row['content']}{SEPARATOR}{content_trans[i]}"
                        
                        results_queue.put((batch_idx, batch_data["rows"]))
                        
                    except Exception as e:
                        print(f"翻译批次 {batch_idx} 失败: {e}")
                        results_queue.put((batch_idx, batch_data["rows"]))
                    
                    finally:
                        batch_queue.task_done()
                        
                except queue.Empty:
                    continue
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            for _ in range(self.max_workers):
                executor.submit(translation_worker)
            
            batch_idx = 0
            pending_batches = {}
            next_batch_idx = 0
            
            with open(self.csv_path, "r", encoding="utf-8-sig", errors="replace") as f_in:
                reader = csv.DictReader(f_in)
                fieldnames = list(reader.fieldnames) if reader.fieldnames else []
                
                self.write_queue.put({"fieldnames": fieldnames})
                
                has_subject = "subject" in fieldnames
                has_content = "content" in fieldnames
                has_langid = "langid" in fieldnames
                
                if not has_subject and not has_content:
                    print("  WARNING: 没有subject或content字段，跳过")
                    return
                
                current_batch = {
                    "rows": [],
                    "subjects": [],
                    "contents": [],
                    "hints": []
                }
                
                for row in reader:
                    self.row_count += 1
                    
                    raw_time = (row.get(TIMESTAMP_COL, "") or "").strip()
                    if len(raw_time) >= 10:
                        d = raw_time[:10]
                        if d < self.min_date: self.min_date = d
                        if d > self.max_date: self.max_date = d
                    
                    if self.row_count <= self.done_rows:
                        continue
                    
                    langid = (row.get("langid", "") or "").strip() if has_langid else ""
                    current_batch["rows"].append(dict(row))
                    current_batch["subjects"].append((row.get("subject", "") or "").strip() if has_subject else "")
                    current_batch["contents"].append((row.get("content", "") or "").strip() if has_content else "")
                    current_batch["hints"].append(langid)
                    
                    if len(current_batch["rows"]) >= self.batch_size:
                        batch_queue.put((batch_idx, current_batch))
                        pending_batches[batch_idx] = batch_idx
                        batch_idx += 1
                        current_batch = {
                            "rows": [],
                            "subjects": [],
                            "contents": [],
                            "hints": []
                        }
                        
                        self._process_results(results_queue, pending_batches, next_batch_idx)
                        
                        if len(pending_batches) > CONCURRENT_BATCHES * 2:
                            time.sleep(0.01)
                    
                    if self.row_count % PROGRESS_SAVE == 0:
                        self._update_progress(f_in)
                        self._save_progress()
                
                if current_batch["rows"]:
                    batch_queue.put((batch_idx, current_batch))
                    pending_batches[batch_idx] = batch_idx
                
                batch_queue.put((None, None))
                
                while pending_batches:
                    self._process_results(results_queue, pending_batches, next_batch_idx)
                    time.sleep(0.01)
    
    def _translate_batch(self, texts, hints):
        """翻译一个批次"""
        items = []
        idx_map = []
        
        for i, (text, hint) in enumerate(zip(texts, hints)):
            t = (text or "").strip()
            if not t:
                continue
            src, tgt = detect_lang(t, hint)
            if src is None:
                continue
            if len(t) > CONTENT_MAX:
                t = t[:CONTENT_MAX]
            items.append({"text": t, "source_lang": src, "target_lang": tgt})
            idx_map.append(i)
        
        if not items:
            return [""] * len(texts)
        
        try:
            raw = self.translator.translate_mixed_batch(items)
        except Exception as e:
            print(f"翻译失败: {e}")
            raw = [{"translated_text": ""} for _ in items]
        
        translated = [""] * len(texts)
        for j, r in enumerate(raw):
            orig_idx = idx_map[j]
            if isinstance(r, dict):
                translated[orig_idx] = r.get("translated_text", r.get("text", ""))
            else:
                translated[orig_idx] = str(r) if r else ""
        
        return translated
    
    def _process_results(self, results_queue, pending_batches, next_batch_idx):
        """处理已完成的翻译结果"""
        while not results_queue.empty():
            try:
                batch_idx, rows = results_queue.get_nowait()
                if batch_idx in pending_batches:
                    self.write_queue.put({"rows": rows})
                    del pending_batches[batch_idx]
            except queue.Empty:
                break
    
    def _update_progress(self, f_in):
        """更新进度显示"""
        current_time = time.time()
        elapsed = current_time - self.start_time
        
        if elapsed > 0:
            speed = (self.row_count - self.done_rows) / elapsed
            
            # 计算瞬时速度
            time_since_last = current_time - self.last_update_time
            if time_since_last >= 1.0:
                instant_speed = (self.row_count - self.last_row_count) / time_since_last
                self.last_update_time = current_time
                self.last_row_count = self.row_count
            else:
                instant_speed = speed
            
            bytes_read = f_in.tell()
            pct_est = min(bytes_read / self.file_size, 1.0) if self.file_size > 0 else 0
            remaining = (elapsed / pct_est * (1 - pct_est)) if pct_est > 0.001 else 0
            
            bar_w = 30
            filled = int(bar_w * pct_est)
            bar = "█" * filled + "░" * (bar_w - filled)
            
            sys.stdout.write(
                f"\r  翻译中 |{bar}| {self.row_count:,}行 "
                f"({pct_est*100:.1f}%) "
                f"平均速度:{speed:.0f}行/s "
                f"瞬时速度:{instant_speed:.0f}行/s "
                f"剩余≈{fmt_time(remaining)}  "
            )
            sys.stdout.flush()
    
    def _save_progress(self):
        """保存进度"""
        with open(self.progress_file, "w") as pf:
            pf.write(str(self.row_count))
    
    def _finalize(self):
        """完成处理"""
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
        
        elapsed = time.time() - self.start_time
        speed = (self.row_count - self.done_rows) / elapsed if elapsed > 0 else 0
        
        bar = "█" * 30
        sys.stdout.write(f"\r  翻译中 |{bar}| {self.row_count:,}行 (100%) 耗时 {fmt_time(elapsed)}         \n")
        sys.stdout.flush()
        
        print(f"\n  SUCCESS: 翻译完成!")
        print(f"     总行数: {self.row_count:,}")
        print(f"     翻译行数: {self.translated_rows:,}")
        print(f"     耗时: {fmt_time(elapsed)}")
        print(f"     平均速度: {speed:.0f} 行/s")
        print(f"     日期范围: {self.min_date} ~ {self.max_date}")
        
        if self.min_date != "9999-99-99" and self.max_date != "0000-00-00":
            try:
                date_tag = f"{self.min_date[5:7]}{self.min_date[8:10]}至{self.max_date[5:7]}{self.max_date[8:10]}"
            except:
                date_tag = "日期异常"
        else:
            date_tag = "无日期"
        
        final_name = f"{date_tag}_翻译_{self.name_no_ext}.csv"
        final_path = os.path.join(os.path.dirname(self.csv_path), final_name)
        
        if os.path.exists(final_path):
            ts = time.strftime("%H%M%S")
            final_name = f"{date_tag}_翻译_{self.name_no_ext}_{ts}.csv"
            final_path = os.path.join(os.path.dirname(self.csv_path), final_name)
        
        os.rename(self.temp_out, final_path)
        print(f"     输出文件: {final_name}")
        
        return final_path


def main():
    parser = argparse.ArgumentParser(description="超高速CSV翻译工具 - 目标4000-5000行/s")
    parser.add_argument("files", nargs="*", help="要翻译的CSV文件")
    parser.add_argument("--api", default=None, help="NLLB API地址")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH, help=f"批次大小 (默认{DEFAULT_BATCH})")
    parser.add_argument("--workers", type=int, default=MAX_WORKERS, help=f"并发线程数 (默认{MAX_WORKERS})")
    args = parser.parse_args()

    print()
    print("╔══════════════════════════════════════════════╗")
    print("║   🚀 超高速CSV翻译工具                       ║")
    print("║   目标速度: 4000-5000 行/s                   ║")
    print("║   多线程并发 + 大批量处理                    ║")
    print("╚══════════════════════════════════════════════╝")
    print()

    if args.files:
        csv_files = [os.path.abspath(f) for f in args.files]
    else:
        all_csv = sorted(glob.glob(os.path.join(os.getcwd(), "*.csv")))
        csv_files = [f for f in all_csv if "_翻译_" not in os.path.basename(f)]

    if not csv_files:
        print("  ERROR: 未找到CSV文件!")
        sys.exit(1)

    print(f"  找到 {len(csv_files)} 个CSV文件:")
    for f in csv_files:
        print(f"     - {os.path.basename(f)} ({fmt_size(os.path.getsize(f))})")
    print()

    print("━━━ 初始化翻译器 ━━━")
    api_url = args.api or "http://192.168.212.134:8001"
    translator = NLLBTranslator(api_url=api_url)

    print("  检查API连接...", end="", flush=True)
    if translator.check_health():
        print(" 成功!")
    else:
        print(" 失败!")
        print(f"  请确保NLLB服务运行中: {api_url}")
        sys.exit(1)

    print(f"  批次大小: {args.batch}")
    print(f"  并发线程: {args.workers}")
    print()

    total_start = time.time()
    results = []

    for idx, csv_file in enumerate(csv_files):
        print(f"━━━ [{idx+1}/{len(csv_files)}] 处理文件 ━━━")
        processor = UltraFastCSVProcessor(csv_file, translator, args.batch, args.workers)
        result = processor.process()
        if result:
            results.append(result)
        print()

    total_elapsed = time.time() - total_start
    print("=" * 40)
    print(f"  全部完成!")
    print(f"  处理文件: {len(results)}/{len(csv_files)}")
    print(f"  总耗时: {fmt_time(total_elapsed)}")
    print("=" * 40)
    for r in results:
        print(f"  - {os.path.basename(r)}")
    print("=" * 40)
    print()


if __name__ == "__main__":
    main()
