#!/usr/bin/env python3
"""
Azure OpenAI CSV 翻译脚本 - 针对Azure API限制优化版
专门针对 Azure OpenAI API 的并发和速率限制进行优化。
使用单线程顺序处理 + 批量翻译，避免并发冲突。

用法:
  python3 translate_csv_azure_optimized.py 某文件.csv
  python3 translate_csv_azure_optimized.py 某文件.csv --batch 10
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

from azure_translator import AzureTranslator

# ============ 配置 ============
SEPARATOR = "----<翻译>---"
DEFAULT_BATCH = 10         # 批次大小，根据API限制调整
CONTENT_MAX = 1000         # content 超过此长度截断后翻译
TIMESTAMP_COL = "@timestamp"
# ===============================


def fmt_size(nbytes):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if nbytes < 1024.0:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024.0
    return f"{nbytes:.1f} PB"


def fmt_time(seconds):
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        m = int(seconds / 60)
        s = seconds % 60
        return f"{m}m {s:.0f}s"
    else:
        h = int(seconds / 3600)
        m = int((seconds % 3600) / 60)
        return f"{h}h {m}m"


class OptimizedCSVProcessor:
    """优化的CSV处理器，针对Azure API限制"""
    
    def __init__(self, input_file, translator, batch_size=10):
        self.input_file = input_file
        self.translator = translator
        self.batch_size = batch_size
        self.progress_file = input_file.replace('.csv', '_progress.txt')
        
    def _load_progress(self):
        """加载进度"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return int(f.read().strip())
            except:
                return 0
        return 0
    
    def _save_progress(self, processed_count):
        """保存进度"""
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                f.write(str(processed_count))
        except:
            pass
    
    def _translate_row(self, row):
        """翻译单行数据"""
        # 翻译 subject
        if 'subject' in row and row['subject'] and row['subject'].strip():
            subject = row['subject'].strip()
            if len(subject) > CONTENT_MAX:
                subject = subject[:CONTENT_MAX]
            translated = self.translator.translate(subject)
            if translated and not translated.startswith('['):
                row['subject'] = f"{row['subject']}{SEPARATOR}{translated}"
        
        # 翻译 content
        if 'content' in row and row['content'] and row['content'].strip():
            content = row['content'].strip()
            if len(content) > CONTENT_MAX:
                content = content[:CONTENT_MAX]
            translated = self.translator.translate(content)
            if translated and not translated.startswith('['):
                row['content'] = f"{row['content']}{SEPARATOR}{translated}"
        
        return row
    
    def _translate_batch(self, rows):
        """批量翻译"""
        return [self._translate_row(row) for row in rows]
    
    def process_csv(self):
        """处理CSV文件"""
        output_file = self.input_file.replace('.csv', '_翻译.csv')
        
        # 加载进度
        start_row = self._load_progress()
        
        # 统计总行数
        print(f"  📊 统计文件行数...", end='', flush=True)
        with open(self.input_file, 'r', encoding='utf-8', errors='replace') as f:
            total_lines = sum(1 for _ in f) - 1  # 减去表头
        print(f" 共 {total_lines:,} 行")
        
        if start_row > 0:
            print(f"  📍 从第 {start_row} 行继续...")
        
        start_time = time.time()
        processed_count = start_row
        success_count = 0
        
        with open(self.input_file, 'r', encoding='utf-8', errors='replace') as infile:
            reader = csv.DictReader(infile)
            
            # 跳过已处理的行
            for _ in range(start_row):
                try:
                    next(reader)
                except StopIteration:
                    break
            
            # 读取第一批
            batch = []
            for row in reader:
                batch.append(row)
                if len(batch) >= self.batch_size:
                    break
            
            # 准备输出文件
            if start_row == 0:
                with open(output_file, 'w', encoding='utf-8', newline='', errors='replace') as outfile:
                    writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
                    writer.writeheader()
            
            # 处理批次
            with open(output_file, 'a', encoding='utf-8', newline='', errors='replace') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
                
                while batch:
                    try:
                        # 翻译批次
                        translated_batch = self._translate_batch(batch)
                        
                        # 写入结果
                        writer.writerows(translated_batch)
                        outfile.flush()
                        
                        success_count += len(batch)
                        processed_count += len(batch)
                        
                        # 保存进度
                        if processed_count % 50 == 0:
                            self._save_progress(processed_count)
                        
                        # 显示进度
                        elapsed = time.time() - start_time
                        if elapsed > 0:
                            speed = processed_count / elapsed
                            progress = (processed_count / total_lines) * 100 if total_lines > 0 else 0
                            print(f"    处理中: {processed_count:,} 行 ({progress:.1f}%) | 速度: {speed:.1f} 行/秒", end='\r')
                        
                        # 读取下一批
                        batch = []
                        for row in reader:
                            batch.append(row)
                            if len(batch) >= self.batch_size:
                                break
                        
                    except Exception as e:
                        print(f"\n  ❌ 处理批次时出错: {e}")
                        break
        
        # 清理进度文件
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
        
        print()  # 换行
        return {
            "success": success_count > 0,
            "total_rows": processed_count,
            "output_file": output_file
        }


def main():
    parser = argparse.ArgumentParser(description='Azure OpenAI CSV 翻译工具 - 优化版')
    parser.add_argument('files', nargs='*', help='要翻译的CSV文件')
    parser.add_argument('--batch', type=int, default=DEFAULT_BATCH, help='批次大小')
    args = parser.parse_args()
    
    print("╔══════════════════════════════════════════════╗")
    print("║   🚀 Azure OpenAI CSV 翻译工具 - 优化版     ║")
    print("║   针对API限制优化，稳定高效                 ║")
    print("╚══════════════════════════════════════════════╝")
    print()
    
    # 确定文件列表
    if args.files:
        csv_files = []
        for pattern in args.files:
            matched = glob.glob(pattern)
            if matched:
                csv_files.extend(matched)
    else:
        csv_files = glob.glob("*.csv")
    
    if not csv_files:
        print("  ❌ 未找到CSV文件")
        return
    
    print(f"  📂 找到 {len(csv_files)} 个 CSV 文件:")
    for f in csv_files:
        size = os.path.getsize(f)
        print(f"     - {os.path.basename(f)} ({fmt_size(size)})")
    print()
    
    # 初始化翻译器
    print("━━━ 初始化 Azure 翻译器 ━━━")
    translator = AzureTranslator()
    
    print("  检查 API...", end="", flush=True)
    if translator.check_health():
        print(" ✅ 连接成功!")
    else:
        print(" ⚠️  API 检查失败，但继续尝试翻译")
    
    print(f"  🧠 批次大小: {args.batch}")
    print()
    
    # 处理每个文件
    total_start = time.time()
    results = []
    
    for csv_file in csv_files:
        print(f"━━━ 处理文件: {os.path.basename(csv_file)} ━━━")
        
        processor = OptimizedCSVProcessor(
            csv_file, 
            translator, 
            batch_size=args.batch
        )
        
        result = processor.process_csv()
        results.append(result)
        
        if result.get("success"):
            print(f"  ✅ 翻译完成!")
            print(f"  📊 总行数: {result.get('total_rows', 0):,}")
            print(f"  💾 输出文件: {result.get('output_file', 'N/A')}")
        else:
            print(f"  ❌ 翻译失败")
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
