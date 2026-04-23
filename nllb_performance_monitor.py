"""
NLLB翻译性能监控和测试工具
"""

import requests
import time
import statistics
from datetime import datetime
import json

API_URL = "http://localhost:8001"

def test_health():
    """测试服务健康状态"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("\n" + "=" * 60)
            print("服务健康状态")
            print("=" * 60)
            print(f"状态: ✅ 运行中")
            print(f"服务: {data.get('message', 'N/A')}")
            print(f"缓存大小: {data.get('cache_size', 0)} 条")
            print(f"优化特性: {data.get('optimization', 'N/A')}")
            return True
        else:
            print("❌ 服务响应异常")
            return False
    except Exception as e:
        print(f"❌ 服务不可用: {e}")
        return False

def test_single_translation():
    """测试单条翻译性能"""
    print("\n" + "=" * 60)
    print("单条翻译性能测试")
    print("=" * 60)
    
    test_cases = [
        ("Hello, how are you today?", "英文"),
        ("Good morning everyone, nice to meet you!", "英文"),
        ("This is a test sentence for translation.", "英文"),
        ("The weather is very nice today.", "英文"),
        ("I love programming in Python.", "英文"),
    ]
    
    times = []
    
    for text, lang in test_cases:
        try:
            start = time.time()
            response = requests.post(
                f"{API_URL}/translate",
                json={
                    "text": text,
                    "source_lang": "eng_Latn",
                    "target_lang": "zho_Hans"
                },
                timeout=10
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                translated = data.get('translated_text', '')
                times.append(elapsed)
                
                print(f"\n[{lang}] {text}")
                print(f"  耗时: {elapsed:.3f}s")
                print(f"  译文: {translated[:50]}...")
            else:
                print(f"\n[{lang}] {text}")
                print(f"  ❌ 错误: {response.status_code}")
                
        except Exception as e:
            print(f"\n[{lang}] {text}")
            print(f"  ❌ 异常: {e}")
    
    if times:
        print("\n性能统计:")
        print(f"  平均耗时: {statistics.mean(times):.3f}s")
        print(f"  最快: {min(times):.3f}s")
        print(f"  最慢: {max(times):.3f}s")
        print(f"  标准差: {statistics.stdev(times):.3f}s")

def test_batch_translation(batch_sizes=[5, 10, 20, 50]):
    """测试批量翻译性能"""
    print("\n" + "=" * 60)
    print("批量翻译性能测试")
    print("=" * 60)
    
    test_texts = [
        "Hello, how are you today?",
        "Good morning everyone!",
        "This is a test sentence.",
        "The weather is nice today.",
        "I love programming.",
        "Nice to meet you!",
        "Thank you very much.",
        "See you tomorrow.",
        "Welcome to our service.",
        "How can I help you?",
        "This is an important message.",
        "Please review the document.",
        "The project is progressing well.",
        "We need to schedule a meeting.",
        "Can you send me the file?",
        "The meeting starts at 9 AM.",
        "I will be there soon.",
        "Please wait a moment.",
        "The report is ready.",
        "Thank you for your help.",
    ]
    
    results = []
    
    for size in batch_sizes:
        # 生成测试文本
        texts = test_texts * (size // len(test_texts) + 1)
        texts = texts[:size]
        
        try:
            start = time.time()
            response = requests.post(
                f"{API_URL}/translate/batch",
                json={
                    "texts": texts,
                    "source_lang": "eng_Latn",
                    "target_lang": "zho_Hans"
                },
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                avg_time = elapsed / size
                speed = size / elapsed if elapsed > 0 else 0
                
                results.append({
                    'size': size,
                    'total_time': elapsed,
                    'avg_time': avg_time,
                    'speed': speed
                })
                
                print(f"\n批量大小: {size} 条")
                print(f"  总耗时: {elapsed:.3f}s")
                print(f"  平均耗时: {avg_time:.3f}s/条")
                print(f"  翻译速度: {speed:.1f} 条/秒")
                
                if 'stats' in data:
                    stats = data['stats']
                    print(f"  缓存命中: {stats.get('cache_hits', 0)}")
                    print(f"  API调用: {stats.get('azure_api_calls', 0)}")
            else:
                print(f"\n批量大小: {size} 条")
                print(f"  ❌ 错误: {response.status_code}")
                
        except Exception as e:
            print(f"\n批量大小: {size} 条")
            print(f"  ❌ 异常: {e}")
    
    if results:
        print("\n批量性能总结:")
        print(f"{'批量大小':<12} {'总耗时':<12} {'平均耗时':<12} {'速度':<12}")
        print("-" * 60)
        for r in results:
            print(f"{r['size']:<12} {r['total_time']:<12.3f} {r['avg_time']:<12.3f} {r['speed']:<12.1f}")

def estimate_file_translation_time(total_rows, avg_time_per_row):
    """估算文件翻译时间"""
    print("\n" + "=" * 60)
    print("文件翻译时间估算")
    print("=" * 60)
    
    total_seconds = total_rows * avg_time_per_row
    hours = total_seconds / 3600
    minutes = total_seconds / 60
    
    print(f"数据量: {total_rows:,} 行")
    print(f"平均速度: {avg_time_per_row:.3f}s/行")
    print(f"估算时间:")
    print(f"  {hours:.1f} 小时")
    print(f"  {minutes:.0f} 分钟")
    
    if hours > 24:
        print(f"  ⚠️  警告: 翻译时间超过24小时，建议优化策略")
    
    return total_seconds

def test_translation_quality():
    """测试翻译质量"""
    print("\n" + "=" * 60)
    print("翻译质量测试")
    print("=" * 60)
    
    test_cases = [
        ("Hello, how are you?", "打招呼"),
        ("The meeting has been scheduled for tomorrow.", "商务场景"),
        ("I am writing to inquire about your services.", "商务邮件"),
        ("Please find attached the requested document.", "商务邮件"),
        ("We need to discuss the project timeline.", "项目管理"),
        ("Can you send me the latest report?", "请求信息"),
        ("The system is running smoothly now.", "技术场景"),
        ("Thank you for your patience and cooperation.", "感谢语"),
    ]
    
    for text, scenario in test_cases:
        try:
            response = requests.post(
                f"{API_URL}/translate",
                json={
                    "text": text,
                    "source_lang": "eng_Latn",
                    "target_lang": "zho_Hans"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                translated = data.get('translated_text', '')
                
                print(f"\n[{scenario}] {text}")
                print(f"  译文: {translated}")
            else:
                print(f"\n[{scenario}] {text}")
                print(f"  ❌ 错误: {response.status_code}")
                
        except Exception as e:
            print(f"\n[{scenario}] {text}")
            print(f"  ❌ 异常: {e}")

def main():
    print("\n" + "=" * 70)
    print("  NLLB翻译性能监控工具")
    print("=" * 70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"API地址: {API_URL}")
    
    # 测试健康状态
    if not test_health():
        print("\n❌ 服务不可用，请先启动翻译服务")
        print("提示: python optimized_nllb_fixed.py")
        return
    
    # 测试单条翻译
    test_single_translation()
    
    # 测试批量翻译
    test_batch_translation([5, 10, 20, 50])
    
    # 估算文件翻译时间
    # 假设文件有100万行
    estimate_file_translation_time(1000000, 0.3)  # 假设平均0.3秒/行
    
    # 测试翻译质量
    test_translation_quality()
    
    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)

if __name__ == "__main__":
    main()
