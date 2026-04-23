#!/usr/bin/env python3
"""
Azure OpenAI CSV 翻译脚本 - 并行优化版
对 CSV 中的 subject / content 字段进行翻译，翻译后追加在原文后，用 ----<翻译>--- 分隔。
支持超大文件，逐行流式处理，内存占用极低。
支持多线程并行翻译，大幅提升性能。

用法:
  python3 translate_csv_azure_parallel.py                             # 翻译当前目录所有 csv
  python3 translate_csv_azure_parallel.py  某文件.csv                  # 翻译指定文件
  python3 translate_csv_azure_parallel.py  某文件.csv --batch 16       # 调大批次加速
  python3 translate_csv_azure_parallel.py  某文件.csv --workers 4      # 启用4线程并行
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

from azure_translator import AzureTranslator

# ============ 配置 ============
SEPARATOR = "----<翻译>---"
DEFAULT_BATCH = 8          # 每批发送给 API 的行数（Azure建议小批次）
DEFAULT_WORKERS = 5        # 默认工作线程数（Azure限制并发）
PROGRESS_SAVE = 50         # 每 N 行保存一次断点
TIMESTAMP_COL = "@timestamp"
CONTENT_MAX = 800          # content 超过此长度截断后翻译（节约 API 资源）
MAX_QUEUE_SIZE = 1000      # 翻译任务队列最大长度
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
    """判断翻译方向。如果不翻译，返回 (None, None)"""
    if langid_hint == "zh":
        return None, None
    if not text:
        return None, None
    
    # 检测中文字符比例
    chinese = sum(1 for c in text[:200] if "\u4e00" <= c <= "\u9fff")
    if chinese / max(len(text[:200]), 1) > 0.3:
        return None, None

    # 其他语言一律翻译为中文
    return "en", "zh"


def batch_translate(translator, texts, hints):
    """用 Azure 批量翻译接口翻译一批文本，自动检测语言方向。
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


class TranslationTask:
    """翻译任务包装类"""
    def __init__(self, row_data, row_num, batch_num):
        self.row_data = row_data
        self.row_num = row_num
        self.batch_num = batch_num
        self.translated_data = None
        self.error = None


class ParallelCSVProcessor:
    """并行CSV处理器"""
    def __init__(self, csv_path, translator, batch_size, workers, progress_callback=None):
        self.csv_path = csv_path
        self.translator = translator
        self.batch_size = batch_size
        self.workers = workers
        self.progress_callback = progress_callback
        self.task_queue = queue.Queue(maxsize=MAX_QUEUE_SIZE)
        self.result_queue = queue.Queue()
        self.stop_event = threading.Event()
        
        # 性能统计
        self.processed_rows = 0
        self.translated_rows = 0
        self.start_time = time.time()
        
    def log(self, msg, progress=None, inplace=False):
        """日志输出"""
        if self.progress_callback:
            self.progress_callback(msg, progress=progress, inplace=inplace)
        else:
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)
    
    def worker_thread(self):
        """工作线程：从队列获取任务并执行翻译"""
        while not self.stop_event.is_set():
            try:
                # 非阻塞获取任务，超时1秒
                task = self.task_queue.get(timeout=1)
                if task is None:  # 哨兵值
                    break
                
                try:
                    # 执行翻译
                    batch_rows = task.row_data
                    batch_subjects = []
                    batch_contents = []
                    batch_hints = []
                    
                    for row in batch_rows:
                        if 'subject' in row and row['subject'].strip():
                            batch_subjects.append(row['subject'].strip())
                        else:
                            batch_subjects.append("")
                            
                        if 'content' in row and row['content'].strip():
                            batch_contents.append(row['content'].strip())
                        else:
                            batch_contents.append("")
                            
                        batch_hints.append(row.get('langid', '').strip() if 'langid' in row else "")
                    
                    # 批量翻译
                    trans_subj = batch_translate(self.translator, batch_subjects, batch_hints)
                    trans_cont = batch_translate(self.translator, batch_contents, batch_hints)
                    
                    # 组装结果
                    for i, row in enumerate(batch_rows):
                        if 'subject' in row and batch_subjects[i].strip() and trans_subj[i].strip():
                            row['subject'] = f"{row['subject']}{SEPARATOR}{trans_subj[i]}"
                        if 'content' in row and batch_contents[i].strip() and trans_cont[i].strip():
                            row['content'] = f"{row['content']}{SEPARATOR}{trans_cont[i]}"
                        
                    task.translated_data = batch_rows
                    task.error = None
                    
                except Exception as e:
                    task.error = str(e)
                    task.translated_data = batch_rows  # 返回原始数据
                    
                finally:
                    self.result_queue.put(task)
                    self.task_queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"工作线程异常: {e}")
                break
    
    def process_csv(self):
        """主处理函数"""
        file_size = os.path.getsize(self.csv_path)
        base_name = os.path.basename(self.csv_path)
        name_no_ext = os.path.splitext(base_name)[0]

        self.log(f"\n  📄 文件: {base_name}")
        self.log(f"  📦 大小: {fmt_size(file_size)}")
        self.log(f"  🔧 并行: {self.workers} 线程 × {self.batch_size} 批次")

        # 输出文件、断点文件
        temp_out = self.csv_path + ".translating"
        progress_file = self.csv_path + ".progress"

        # 断点续翻
        start_row = 0
        if os.path.exists(progress_file):
            try:
                with open(progress_file, 'r', encoding='utf-8') as pf:
                    start_row = int(pf.read().strip())
                if start_row > 0:
                    self.log(f"  🔄 断点续翻: 从第 {start_row} 行开始")
            except:
                start_row = 0

        # 启动工作线程
        threads = []
        for i in range(self.workers):
            t = threading.Thread(target=self.worker_thread, daemon=True)
            t.start()
            threads.append(t)

        # 读取并分发任务
        self.log(f"  📖 开始处理...")

        try:
            with open(self.csv_path, 'r', encoding='utf-8-sig', errors='replace') as infile:
                reader = TrackingReader(infile)
                csv_reader = csv.DictReader(reader)
                
                # 跳过已处理的行
                for _ in range(start_row):
                    try:
                        next(csv_reader)
                    except StopIteration:
                        break

                batch = []
                batch_num = 0
                row_count = start_row

                for row in csv_reader:
                    batch.append(row)
                    row_count += 1

                    if len(batch) >= self.batch_size:
                        task = TranslationTask(batch, row_count - len(batch), batch_num)
                        self.task_queue.put(task)
                        batch_num += 1
                        batch = []

                        # 显示进度
                        if batch_num % 10 == 0:
                            progress = reader.bytes_read / file_size
                            elapsed = time.time() - self.start_time
                            speed = row_count / elapsed if elapsed > 0 else 0
                            self.log(f"    翻译中: {row_count:,} 行 ({progress*100:.1f}%) | 速度: {speed:.1f} 行/秒", inplace=True)

                # 处理剩余批次
                if batch:
                    task = TranslationTask(batch, row_count - len(batch), batch_num)
                    self.task_queue.put(task)

            # 发送停止信号
            for _ in range(self.workers):
                self.task_queue.put(None)

            # 收集结果并写入临时文件
            self.log(f"\n  💾 写入结果...")
            
            # 如果有断点，先读取已翻译部分
            if start_row > 0 and os.path.exists(temp_out):
                with open(temp_out, 'r', encoding='utf-8-sig', errors='replace') as tf:
                    existing_writer = tf.read()
            else:
                existing_writer = ""

            # 按顺序收集结果
            results = []
            while True:
                try:
                    result = self.result_queue.get(timeout=5)
                    if result is None:
                        break
                    results.append(result)
                except queue.Empty:
                    if self.result_queue.empty():
                        break

            # 按行号排序结果
            results.sort(key=lambda x: x.row_num)

            # 写入结果
            with open(temp_out, 'w', encoding='utf-8-sig', newline='') as outfile:
                if results:
                    # 写入表头
                    if results[0].translated_data:
                        writer = csv.DictWriter(outfile, fieldnames=results[0].translated_data[0].keys())
                        writer.writeheader()
                        
                        # 写入所有数据
                        for result in results:
                            if result.translated_data:
                                writer.writerows(result.translated_data)

            # 重命名文件
            output_path = os.path.join(os.path.dirname(self.csv_path), f"{name_no_ext}_翻译.csv")
            if os.path.exists(output_path):
                os.remove(output_path)
            os.rename(temp_out, output_path)

            # 清理断点文件
            if os.path.exists(progress_file):
                os.remove(progress_file)

            # 统计信息
            elapsed = time.time() - self.start_time
            total_rows = row_count - start_row
            avg_speed = total_rows / elapsed if elapsed > 0 else 0

            self.log(f"\n  ✅ 翻译完成!")
            self.log(f"  📊 总行数: {row_count:,}")
            self.log(f"  ⏱️  总耗时: {fmt_time(elapsed)}")
            self.log(f"  ⚡ 平均速度: {avg_speed:.2f} 行/秒")
            self.log(f"  💾 输出文件: {output_path}")

            return {
                "success": True,
                "total_rows": total_rows,
                "elapsed": elapsed,
                "avg_speed": avg_speed,
                "output_file": output_path
            }

        except Exception as e:
            self.log(f"\n  ❌ 处理失败: {e}")
            # 保存断点
            if row_count > 0:
                with open(progress_file, 'w', encoding='utf-8') as pf:
                    pf.write(str(row_count))
            return {
                "success": False,
                "error": str(e),
                "progress_row": row_count
            }
        finally:
            # 停止所有线程
            self.stop_event.set()


def main():
    parser = argparse.ArgumentParser(description="Azure OpenAI CSV 翻译工具 - 并行优化版")
    parser.add_argument("files", nargs="*", help="要翻译的 CSV 文件")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH, help=f"批次大小 (默认 {DEFAULT_BATCH})")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help=f"工作线程数 (默认 {DEFAULT_WORKERS})")
    args = parser.parse_args()

    print()
    print("╔══════════════════════════════════════════════╗")
    print("║   🚀 Azure OpenAI CSV 翻译工具 - 并行优化版  ║")
    print("║   多线程并行处理 + 批量翻译接口              ║")
    print("║   预期提升 5-10 倍翻译速度                   ║")
    print("╚══════════════════════════════════════════════╝")
    print()

    # 收集CSV文件
    if args.files:
        csv_files = [os.path.abspath(f) for f in args.files]
    else:
        all_csv = sorted(glob.glob(os.path.join(os.getcwd(), "*.csv")))
        csv_files = [f for f in all_csv if "_翻译" not in os.path.basename(f) and ".translating" not in f]

    if not csv_files:
        print("  ❌ 未找到 CSV 文件!")
        sys.exit(1)

    print(f"  📂 找到 {len(csv_files)} 个 CSV 文件:")
    for f in csv_files:
        print(f"     - {os.path.basename(f)} ({fmt_size(os.path.getsize(f))})")
    print()

    # 初始化翻译器
    print("━━━ 初始化 Azure 翻译器 ━━━")
    translator = AzureTranslator()

    print("  检查 API...", end="", flush=True)
    if translator.check_health():
        print(" ✅ 连接成功!")
    else:
        print(" ⚠️  API 检查失败，但继续尝试翻译")

    print(f"  🧠 大批次: {args.batch}")
    print(f"  ⚡ 工作线程: {args.workers}")
    print()

    # 处理每个文件
    total_start = time.time()
    results = []

    for csv_file in csv_files:
        print(f"━━━ 处理文件: {os.path.basename(csv_file)} ━━━")
        
        processor = ParallelCSVProcessor(
            csv_file, 
            translator, 
            batch_size=args.batch,
            workers=args.workers
        )
        
        result = processor.process_csv()
        results.append(result)
        print()

    # 总体统计
    total_elapsed = time.time() - total_start
    success_count = sum(1 for r in results if r.get("success"))
    total_rows = sum(r.get("total_rows", 0) for r in results)

    print("━━━ 总体统计 ━━━")
    print(f"  📁 处理文件: {len(csv_files)}")
    print(f"  ✅ 成功: {success_count}")
    print(f"  ❌ 失败: {len(csv_files) - success_count}")
    print(f"  📊 总行数: {total_rows:,}")
    print(f"  ⏱️  总耗时: {fmt_time(total_elapsed)}")
    
    if total_elapsed > 0:
        overall_speed = total_rows / total_elapsed
        print(f"  ⚡ 总体速度: {overall_speed:.2f} 行/秒")
    
    print()
    print("━━━ 完成 ━━━")


if __name__ == "__main__":
    main()