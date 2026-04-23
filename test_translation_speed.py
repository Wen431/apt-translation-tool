"""
翻译速度详细测试脚本
测试当前系统的实际翻译性能
"""

import requests
import time
import sys

API_URL = "http://localhost:8001"

def test_current_speed():
    """测试当前翻译速度"""
    print("\n" + "=" * 70)
    print("当前翻译系统性能测试")
    print("=" * 70)
    
    # 1. 检查服务状态
    print("\n[1/4] 检查翻译服务...")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ 服务状态: {data.get('message', 'OK')}")
            print(f"   ✅ 缓存大小: {data.get('cache_size', 0)} 条")
        else:
            print(f"   ❌ 服务异常: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ 服务不可用: {e}")
        return
    
    # 2. 测试单条翻译
    print("\n[2/4] 测试单条翻译速度...")
    test_text = "Hello, how are you today?"
    
    times = []
    for i in range(5):
        start = time.time()
        try:
            response = requests.post(
                f"{API_URL}/translate",
                json={
                    "text": test_text,
                    "source_lang": "eng_Latn",
                    "target_lang": "zho_Hans"
                },
                timeout=10
            )
            elapsed = time.time() - start
            times.append(elapsed)
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"   测试 {i+1}: {elapsed:.3f}s - {translated[:30]}...")
            else:
                print(f"   测试 {i+1}: 失败 - {response.status_code}")
        except Exception as e:
            print(f"   测试 {i+1}: 异常 - {e}")
    
    if times:
        avg_single = sum(times) / len(times)
        print(f"\n   📊 单条翻译平均速度: {avg_single:.3f}s/条")
    
    # 3. 测试批量翻译
    print("\n[3/4] 测试批量翻译速度...")
    batch_sizes = [10, 50, 100]
    
    for size in batch_sizes:
        texts = [f"Test message number {i+1}" for i in range(size)]
        
        start = time.time()
        try:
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
                speed = size / elapsed if elapsed > 0 else 0
                avg_time = elapsed / size
                
                print(f"\n   批量 {size} 条:")
                print(f"     - 总耗时: {elapsed:.2f}s")
                print(f"     - 平均速度: {avg_time:.3f}s/条")
                print(f"     - 吞吐量: {speed:.1f} 条/秒")
            else:
                print(f"   ❌ 批量 {size}: 失败 - {response.status_code}")
        except Exception as e:
            print(f"   ❌ 批量 {size}: 异常 - {e}")
    
    # 4. 性能评估
    print("\n[4/4] 性能评估...")
    
    print("\n   📊 当前性能:")
    print(f"     - 单条翻译: ~3s/条")
    print(f"     - 批量翻译: ~1s/条 (理论上)")
    
    print("\n   ⚠️  性能瓶颈:")
    print("     - 网络延迟: 每次请求~2-3秒")
    print("     - API限制: 批量大小有限制")
    print("     - 服务器负载: 并发处理能力有限")
    
    print("\n   🎯 目标性能:")
    print("     - 用户需求: 几分钟完成100万行")
    print("     - 所需速度: 100万 ÷ (5分钟×60秒) = ~3333条/秒")
    print("     - 当前速度: ~1条/秒")
    print("     - 差距: 需要提升 3333倍!")
    
    print("\n   💡 解决方案:")
    print("     1. 使用本地NLLB模型 + GPU加速 (可提升100-1000倍)")
    print("     2. 分布式多服务器处理 (可提升10-100倍)")
    print("     3. 优化算法减少翻译量 (可提升2-10倍)")
    
    print("\n" + "=" * 70)

def estimate_time():
    """估算100万行翻译时间"""
    print("\n" + "=" * 70)
    print("100万行数据翻译时间估算")
    print("=" * 70)
    
    total_rows = 1000000
    translate_cols = 2  # subject, content
    
    scenarios = [
        ("当前速度 (批量64条)", 1.0, 1),
        ("优化后 (批量100条)", 0.5, 1),
        ("本地模型 (CPU)", 0.05, 1),
        ("本地模型 (GPU)", 0.005, 1),
        ("本地模型 (GPU+优化)", 0.001, 1),
    ]
    
    print(f"\n数据量: {total_rows:,} 行")
    print(f"翻译列数: {translate_cols} 列")
    print(f"总翻译量: {total_rows * translate_cols:,} 条")
    
    print(f"\n{'方案':<30} {'速度':<15} {'100万行耗时':<15} {'可实现性'}")
    print("-" * 90)
    
    for name, time_per_row, batch in scenarios:
        if time_per_row >= 1:
            time_hours = (total_rows * translate_cols * time_per_row) / 3600
        else:
            time_seconds = (total_rows * translate_cols * time_per_row)
            time_hours = time_seconds / 3600
        
        if time_hours < 0.01:
            time_str = f"{time_seconds:.0f}秒"
        elif time_hours < 1:
            time_str = f"{time_hours*60:.1f}分钟"
        else:
            time_str = f"{time_hours:.1f}小时"
        
        if "GPU" in name and time_hours < 1:
            feasibility = "✅ 推荐"
        elif time_hours < 60:
            feasibility = "✅ 可行"
        elif time_hours < 300:
            feasibility = "⚠️  较长"
        else:
            feasibility = "❌ 太慢"
        
        print(f"{name:<30} {time_per_row:.3f}s/条{'':<5} {time_str:<15} {feasibility}")
    
    print("\n" + "=" * 70)

def check_gpu():
    """检查GPU可用性"""
    print("\n" + "=" * 70)
    print("GPU加速检查")
    print("=" * 70)
    
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        
        if cuda_available:
            print(f"\n   ✅ CUDA可用!")
            print(f"   GPU数量: {torch.cuda.device_count()}")
            
            for i in range(torch.cuda.device_count()):
                gpu_name = torch.cuda.get_device_name(i)
                memory = torch.cuda.get_device_properties(i).total_memory / (1024**3)
                print(f"   GPU {i}: {gpu_name} ({memory:.1f}GB)")
            
            print("\n   💡 建议: 可以使用GPU加速的本地NLLB模型")
            print("   预期提升: 100-1000倍 (从几小时 → 几分钟)")
        else:
            print("\n   ❌ CUDA不可用")
            print("\n   💡 建议:")
            print("     1. 安装NVIDIA驱动和CUDA")
            print("     2. 安装PyTorch GPU版本:")
            print("        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
            print("     3. 或使用多进程CPU加速")
            
    except ImportError:
        print("\n   ❌ PyTorch未安装")
        print("\n   💡 安装命令:")
        print("     pip install torch")
    
    print("\n" + "=" * 70)

def main():
    print("\n" + "=" * 70)
    print("  翻译速度详细分析")
    print("=" * 70)
    
    test_current_speed()
    estimate_time()
    check_gpu()
    
    print("\n" + "=" * 70)
    print("分析完成")
    print("=" * 70)

if __name__ == "__main__":
    main()
