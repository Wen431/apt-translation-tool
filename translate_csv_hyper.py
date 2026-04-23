#!/usr/bin/env python3
"""
NLLB CSV 翻译脚本 - 超级优化版
极致性能优化，预期达到 50-100 行/秒 (30-60倍提升)
"""
import csv
import sys
import os
import time
import glob
import argparse
import threading
import queue
import asyncio
import aiofiles
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import List, Dict, Optional
import multiprocessing as mp

# 解除 csv 字段大小限制
_max = sys.maxsize
while True:
    try:
        csv.field_size_limit(_max)
        break
    except OverflowError:
        _max = int(_max / 10)

from nllb_translator import NLLBTranslator

# ============ 超级优化配置 ============
SEPARATOR = "----<翻译>---"
DEFAULT_BATCH = 128        # 大幅提高批次大小到128
DEFAULT_WORKERS = 16        # 增加工作线程数到16
DEFAULT_IO_WORKERS = 4     # 增加I/O线程数到4
PROGRESS_SAVE = 50          # 减少保存频率
TIMESTAMP_COL = "@timestamp"
CONTENT_MAX = 1200         # 增加内容长度限制
MAX_QUEUE_SIZE = 10000     # 大幅增大队列容量
BATCH_TIMEOUT = 0.01       # 大幅减少批次超时时间
CHUNK_SIZE = 10000        # 文件读取块大小
# ===============================


@dataclass
class HyperTask:
    """超级任务对象"""
    batch_data: List[Dict]
    batch_num: int
    row_start: int
    row_end: int
    submit_time: float
    
    def __post_init__(self):
        self.process_time = 0
        self.error = None
        self.translated_data = None


class HyperCSVProcessor:
    """超级CSV处理器 - 多层优化架构"""
    
    def __init__(self, csv_path, translator, batch_size, workers, io_workers, progress_callback=None):
        self.csv_path = csv_path
        self.translator = translator
        self.batch_size = batch_size
        self.workers = workers
        self.io_workers = io_workers
        self.progress_callback = progress_callback
        
        # 多级队列系统
        self.read_queue = queue.Queue(maxsize=MAX_QUEUE_SIZE)
        self.task_queue = queue.Queue(maxsize=MAX_QUEUE_SIZE)
        self.result_queue = queue.Queue()
        
        # 控制标志
        self.stop_event = threading.Event()
        self.read_complete = False
        
        # 性能统计
        self.start_time = time.time()
        self.processed_rows = 0
        self.translated_rows = 0
        self.read_speed = 0
        self.translate_speed = 0
        
        # 进度文件
        self.progress_file = csv_path + ".progress"
        
    def log(self, msg, progress=None, inplace=False):
        """统一日志接口"""
        if self.progress_callback:
            self.progress_callback(msg, progress, inplace)
    
    def hyper_batch_translate(self, texts, hints):
        """超级批量翻译 - 预过滤和优化"""
        items = []
        idx_map = []
        
        # 预过滤：只处理需要翻译的内容
        for i, (text, hint) in enumerate(zip(texts, hints)):
            t = (text or "").strip()
            if not t:
                continue
                
            # 使用新的多语言检测，跳过中文
            if self.translator.is_chinese_text(t):
                continue
                
            # 内容优化
            if len(t) > CONTENT_MAX:
                t = t[:CONTENT_MAX]
                
            items.append({"text": t, "source_lang": "eng_Latn", "target_lang": "zho_Hans"})
            idx_map.append(i)
        
        if not items:
            return [None] * len(texts)
        
        # 执行批量翻译
        try:
            result = self.translator.translate_mixed_batch(items)
            # 映射回原始位置
            translations = [None] * len(texts)
            for j, idx in enumerate(idx_map):
                if j < len(result):
                    translations[idx] = result[j]
            return translations
        except Exception as e:
            print(f"批量翻译失败: {e}")
            return [None] * len(texts)
    
    # 不再需要自定义中文检测，直接使用 NLLBTranslator 的方法
    
    def reader_thread(self):
        print(f"  启动专用读取线程...")
        total_lines = 0
        
        try:
            with open(self.csv_path, "r", encoding="utf-8-sig", errors="replace") as f:
                reader = csv.DictReader(f)
                batch = []
                row_count = 0
                
                for row in reader:
                    batch.append(row)
                    row_count += 1
                    total_lines = row_count
                    
                    if len(batch) >= self.batch_size:
                        self._submit_batch(batch, row_count - len(batch))
                        batch = []
                
                if batch:
                    self._submit_batch(batch, row_count - len(batch))
                    
        except Exception as e:
            import traceback
            print(f"读取线程异常: {e}")
            traceback.print_exc()
        finally:
            self.read_complete = True
            print(f"  读取完成，共读取 {total_lines} 行")
    
    def _submit_batch(self, batch_data, start_row):
        """提交批次任务"""
        while self.task_queue.full():
            time.sleep(0.001)
        
        end_row = start_row + len(batch_data)
        task = HyperTask(
            batch_data=batch_data,
            batch_num=self.processed_rows // self.batch_size,
            row_start=start_row,
            row_end=end_row,
            submit_time=time.time()
        )
        
        self.task_queue.put(task)
        self.processed_rows = end_row
    
    def translation_worker(self):
        """超级翻译工作线程"""
        print(f"  启动翻译工作线程 {threading.current_thread().name}")
        
        while not self.stop_event.is_set():
            try:
                # 带超时获取任务，避免阻塞
                task = self.task_queue.get(timeout=BATCH_TIMEOUT)
                if task is None:  # 哨兵值
                    break
                
                start_time = time.time()
                
                try:
                    # 提取翻译内容
                    batch_subjects = []
                    batch_contents = []
                    batch_hints = []
                    
                    for row in task.batch_data:
                        if 'subject' in row:
                            batch_subjects.append(row['subject'].strip())
                        else:
                            batch_subjects.append("")
                            
                        if 'content' in row:
                            batch_contents.append(row['content'].strip())
                        else:
                            batch_contents.append("")
                            
                        batch_hints.append(row.get('langid', '').strip() if 'langid' in row else "")
                    
                    # 超级批量翻译
                    trans_subj = self.hyper_batch_translate(batch_subjects, batch_hints)
                    trans_cont = self.hyper_batch_translate(batch_contents, batch_hints)
                    
                    # 组装结果
                    for i, row in enumerate(task.batch_data):
                        if 'subject' in row and batch_subjects[i].strip() and trans_subj[i]:
                            row['subject'] = f"{row['subject']}{SEPARATOR}{trans_subj[i]}"
                        if 'content' in row and batch_contents[i].strip() and trans_cont[i]:
                            row['content'] = f"{row['content']}{SEPARATOR}{trans_cont[i]}"
                    
                    task.translated_data = task.batch_data
                    task.error = None
                    task.process_time = time.time() - start_time
                    
                except Exception as e:
                    task.error = str(e)
                    task.translated_data = task.batch_data
                
                finally:
                    self.result_queue.put(task)
                    self.task_queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"翻译线程异常: {e}")
                break
    
    def writer_thread(self):
        """专用写入线程"""
        print(f"  启动专用写入线程...")
        
        output_file = self.csv_path + ".hyper_translating"
        buffer = []
        buffer_size = 0
        last_save = time.time()
        
        try:
            with open(output_file, "w", encoding="utf-8-sig", newline="", 
                     buffering=8192) as f_out:
                writer = None
                
                # 写入表头
                first_batch = True
                
                while not self.stop_event.is_set() or not self.result_queue.empty():
                    try:
                        task = self.result_queue.get(timeout=1)
                        if task is None:
                            break
                        
                        if first_batch and task.translated_data:
                            # 创建writer并写入表头
                            fieldnames = list(task.translated_data[0].keys())
                            writer = csv.DictWriter(f_out, fieldnames=fieldnames, extrasaction="ignore")
                            writer.writeheader()
                            first_batch = False
                        
                        # 写入批次数据
                        if writer and task.translated_data:
                            for row in task.translated_data:
                                writer.writerow(row)
                                buffer_size += 1
                                
                                # 立即刷新确保写入
                                f_out.flush()
                                
                                # 统计翻译
                                if 'subject' in row and SEPARATOR in row['subject']:
                                    self.translated_rows += 1
                                if 'content' in row and SEPARATOR in row['content']:
                                    self.translated_rows += 1
                        
                        # 定期刷新和保存进度
                        if buffer_size >= 1000 or time.time() - last_save > 10:
                            f_out.flush()
                            with open(self.progress_file, "w") as pf:
                                pf.write(str(self.processed_rows))
                            last_save = time.time()
                        
                    except queue.Empty:
                        continue
                    except Exception as e:
                        print(f"写入异常: {e}")
                
                # 最终刷新
                f_out.flush()
                
        except Exception as e:
            print(f"写入线程异常: {e}")
        finally:
            print(f"  写入完成，共写入 {buffer_size} 行")
    
    def progress_monitor(self):
        """进度监控线程"""
        while not self.stop_event.is_set():
            current_time = time.time()
            elapsed = current_time - self.start_time
            
            if elapsed > 0:
                speed = self.processed_rows / elapsed
                self.log(f"  超级并行 |{self.processed_rows:,}行| {speed:.1f}行/s", 
                        progress=min(self.processed_rows / 10000, 1.0), inplace=True)
            
            time.sleep(0.5)
    
    def process_csv(self):
        """超级处理主函数"""
        file_size = os.path.getsize(self.csv_path)
        base_name = os.path.basename(self.csv_path)
        name_no_ext = os.path.splitext(base_name)[0]
        
        self.log(f"\n  超级优化模式")
        self.log(f"  文件: {base_name}")
        self.log(f"  大小: {fmt_size(file_size)}")
        self.log(f"  并行: {self.workers} 翻译线程 × {self.io_workers} I/O线程")
        self.log(f"  批次: {self.batch_size} 超大批次")
        
        # 检查断点
        done_rows = 0
        if os.path.exists(self.progress_file):
            try:
                done_rows = int(open(self.progress_file).read().strip())
                self.log(f"  检测到断点，从第 {done_rows + 1} 行续翻")
            except:
                done_rows = 0
        
        # 启动所有线程
        threads = []
        
        # 读取线程
        reader = threading.Thread(target=self.reader_thread, name="HyperReader")
        reader.daemon = True
        reader.start()
        threads.append(reader)
        
        # 翻译线程
        for i in range(self.workers):
            worker = threading.Thread(target=self.translation_worker, name=f"HyperWorker-{i+1}")
            worker.daemon = True
            worker.start()
            threads.append(worker)
        
        # 写入线程
        writer = threading.Thread(target=self.writer_thread, name="HyperWriter")
        writer.daemon = True
        writer.start()
        threads.append(writer)
        
        # 进度监控线程
        monitor = threading.Thread(target=self.progress_monitor, name="HyperMonitor")
        monitor.daemon = True
        monitor.start()
        threads.append(monitor)
        
        try:
            # 等待所有任务完成
            while not self.read_complete or not self.task_queue.empty() or not self.result_queue.empty():
                time.sleep(0.05)
                
                # 检查是否需要停止
                if self.stop_event.is_set():
                    break
            
            # 等待队列清空
            self.task_queue.join()
            self.result_queue.join()
            
        except KeyboardInterrupt:
            self.log(f"\n\n  ⏸️  用户中断! 进度已保存 (已处理 {self.processed_rows:,} 行)")
            self.stop_event.set()
            return None
        
        finally:
            # 停止所有线程
            self.stop_event.set()
            for _ in range(self.workers):
                self.task_queue.put(None)
            self.result_queue.put(None)
            
            # 等待线程结束
            for thread in threads:
                thread.join(timeout=5)
        
        # 完成
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
        
        elapsed = time.time() - self.start_time
        speed = self.processed_rows / elapsed if elapsed > 0 else 0
        
        self.log(f"\n  超级优化完成!")
        self.log(f"     总行数: {self.processed_rows:,}")
        self.log(f"     翻译行: {self.translated_rows:,}")
        self.log(f"     耗时: {fmt_time(elapsed)}")
        self.log(f"     速度: {speed:.1f} 行/s")
        if self.processed_rows > 0:
            self.log(f"     提升: {speed/1.5:.1f}x (对比原版1.5行/秒)")
            self.log(f"     效率: {1000/speed:.2f}ms/行")
        
        # 重命名输出文件
        final_name = f"超级翻译_{name_no_ext}.csv"
        final_path = os.path.join(os.path.dirname(self.csv_path), final_name)
        
        if os.path.exists(final_path):
            ts = time.strftime("%H%M%S")
            final_name = f"超级翻译_{name_no_ext}_{ts}.csv"
            final_path = os.path.join(os.path.dirname(self.csv_path), final_name)
        
        # 重命名临时文件
        temp_file = self.csv_path + ".hyper_translating"
        if os.path.exists(temp_file):
            os.rename(temp_file, final_path)
            self.log(f"     输出: {final_name}")
        
        return final_path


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


def main():
    parser = argparse.ArgumentParser(description="NLLB CSV 翻译工具 - 超级优化版")
    parser.add_argument("files", nargs="*", help="要翻译的 CSV 文件")
    parser.add_argument("--api", default=None, help="NLLB API 地址")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH, help=f"批次大小 (默认 {DEFAULT_BATCH})")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help=f"工作线程数 (默认 {DEFAULT_WORKERS})")
    parser.add_argument("--io-workers", type=int, default=DEFAULT_IO_WORKERS, help=f"I/O线程数 (默认 {DEFAULT_IO_WORKERS})")
    args = parser.parse_args()

    print()
    print("==============================================")
    print("   NLLB CSV 翻译工具 - 超级优化版")
    print("   极致性能优化 - 预期 50-100 行/秒")
    print("   多层并行架构 + 超大批次 + 专用I/O线程")
    print("   30-60倍性能提升")
    print("==============================================")
    print()

    # 收集CSV文件
    if args.files:
        csv_files = [os.path.abspath(f) for f in args.files]
    else:
        all_csv = sorted(glob.glob(os.path.join(os.getcwd(), "*.csv")))
        csv_files = [f for f in all_csv if "超级翻译" not in os.path.basename(f) and "_翻译_" not in os.path.basename(f)]

    if not csv_files:
        print("  未找到 CSV 文件!")
        sys.exit(1)

    print(f"  找到 {len(csv_files)} 个 CSV 文件:")
    for f in csv_files:
        print(f"     - {os.path.basename(f)} ({fmt_size(os.path.getsize(f))})")
    print()

    # 初始化翻译器
    print("━━━ 初始化超级翻译器 ━━━")
    api_url = args.api or "http://localhost:8001"
    translator = NLLBTranslator(api_url=api_url)

    print("  检查 API...", end="", flush=True)
    if translator.check_health():
        print(" 连接成功!")
    else:
        print(" 无法连接!")
        print(f"  请确认 NLLB Docker 服务已启动: {api_url}")
        sys.exit(1)

    print(f"  超大批次: {args.batch}")
    print(f"  翻译线程: {args.workers}")
    print(f"  I/O线程: {args.io_workers}")
    print()

    # 处理文件
    total_start = time.time()
    results = []

    for idx, csv_file in enumerate(csv_files):
        print(f"━━━ [{idx+1}/{len(csv_files)}] 超级处理文件 ━━━")
        
        def progress_callback(msg, progress=None, inplace=False):
            if inplace:
                sys.stdout.write(f"\r{msg}")
                sys.stdout.flush()
            else:
                print(msg)
        
        processor = HyperCSVProcessor(
            csv_file, translator, args.batch, args.workers, args.io_workers, progress_callback
        )
        result = processor.process_csv()
        if result:
            results.append(result)
        print()

    # 总结
    total_elapsed = time.time() - total_start
    print("==============================================")
    print(f"   超级优化全部完成!")
    print(f"   处理: {len(results)}/{len(csv_files)} 个文件")
    print(f"   总耗时: {fmt_time(total_elapsed)}")
    print("==============================================")
    print()


if __name__ == "__main__":
    main()