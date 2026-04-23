#!/usr/bin/env python3
"""
测试超高速翻译性能
"""
import sys
import os
import time
import csv

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nllb_translator import NLLBTranslator


def create_test_csv(filename, rows=1000):
    """创建测试CSV文件"""
    print(f"创建测试文件: {filename} ({rows} 行)")
    
    test_data = []
    for i in range(rows):
        test_data.append({
            "subject": f"Test subject {i}: This is a test email about project updates",
            "content": f"Test content {i}: This is the main content of the email. It contains important information about the project status and next steps.",
            "langid": "en",
            "@timestamp": "2024-04-17T10:00:00Z"
        })
    
    with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["subject", "content", "langid", "@timestamp"])
        writer.writeheader()
        writer.writerows(test_data)
    
    print(f"✅ 测试文件创建完成")


def test_translation_speed(api_url, batch_size):
    """测试翻译速度"""
    print(f"\n{'='*50}")
    print(f"测试翻译性能")
    print(f"{'='*50}")
    print(f"API地址: {api_url}")
    print(f"批量大小: {batch_size}")
    print(f"{'='*50}\n")
    
    # 初始化翻译器
    print("初始化翻译器...")
    translator = NLLBTranslator(api_url=api_url)
    
    if not translator.check_health():
        print("❌ API连接失败!")
        return
    
    print("✅ API连接成功\n")
    
    # 准备测试数据
    test_texts = [
        "This is a test sentence for translation performance testing.",
        "Another test sentence to measure translation speed.",
        "The quick brown fox jumps over the lazy dog.",
        "Machine translation has improved significantly in recent years.",
        "Testing the performance of the NLLB translation model.",
    ] * 100  # 500个句子
    
    print(f"测试数据: {len(test_texts)} 个句子")
    print(f"预计翻译数量: ~{len(test_texts)} 行\n")
    
    # 测试翻译
    print("开始翻译测试...")
    start_time = time.time()
    
    items = []
    for text in test_texts:
        items.append({
            "text": text,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        })
    
    # 分批翻译
    results = []
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_results = translator.translate_mixed_batch(batch)
        results.extend(batch_results)
        
        progress = (i + batch_size) / len(items) * 100
        print(f"进度: {min(progress, 100):.1f}%", end='\r')
    
    elapsed = time.time() - start_time
    speed = len(test_texts) / elapsed if elapsed > 0 else 0
    
    print(f"\n\n{'='*50}")
    print(f"测试结果")
    print(f"{'='*50}")
    print(f"翻译数量: {len(results)} 行")
    print(f"耗时: {elapsed:.2f} 秒")
    print(f"速度: {speed:.0f} 行/s")
    print(f"{'='*50}\n")
    
    # 显示一些翻译结果
    print("翻译结果示例:")
    for i in range(min(3, len(results))):
        original = test_texts[i]
        translated = results[i] if i < len(results) else ""
        print(f"\n原文: {original}")
        print(f"译文: {translated}")
    
    # 评估性能
    print(f"\n{'='*50}")
    if speed >= 4000:
        print(f"✅ 优秀! 速度达到 {speed:.0f} 行/s，超过目标 4000 行/s")
    elif speed >= 3000:
        print(f"✅ 良好! 速度达到 {speed:.0f} 行/s，接近目标 4000 行/s")
    elif speed >= 2000:
        print(f"⚠️  一般! 速度达到 {speed:.0f} 行/s，需要进一步优化")
    else:
        print(f"❌ 较慢! 速度只有 {speed:.0f} 行/s，需要大幅优化")
    print(f"{'='*50}\n")
    
    return speed


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="测试超高速翻译性能")
    parser.add_argument("--api", default="http://192.168.212.134:8001", help="NLLB API地址")
    parser.add_argument("--batch", type=int, default=256, help="批量大小")
    parser.add_argument("--create-test", action="store_true", help="创建测试文件")
    
    args = parser.parse_args()
    
    if args.create_test:
        create_test_csv("test_speed.csv", rows=1000)
    
    speed = test_translation_speed(args.api, args.batch)
    
    print(f"\n建议:")
    if speed < 2000:
        print("- 增加批量大小: --batch 512")
        print("- 检查网络连接和API服务器性能")
        print("- 使用超高速翻译脚本: python translate_csv_ultra_fast.py")
    elif speed < 4000:
        print("- 增加批量大小: --batch 512")
        print("- 使用超高速翻译脚本: python translate_csv_ultra_fast.py --workers 16")
    else:
        print("- 当前性能已达到目标，可以直接使用")
        print("- 使用命令: python translate_csv_ultra_fast.py <文件名>")
