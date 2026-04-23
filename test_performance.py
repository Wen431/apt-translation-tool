#!/usr/bin/env python3
"""
性能测试脚本
"""

import time
import requests
import csv
import tempfile
import os

def create_test_csv(rows=100):
    """创建测试CSV文件"""
    test_data = []
    for i in range(rows):
        test_data.append({
            'subject': f'Test Subject {i+1}',
            'content': f'This is test content number {i+1}. Hello world, how are you today? I hope this translation works well.'
        })
    
    # 写入临时文件
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8')
    writer = csv.DictWriter(temp_file, fieldnames=['subject', 'content'])
    writer.writeheader()
    writer.writerows(test_data)
    temp_file.close()
    
    return temp_file.name

def test_api_performance():
    """测试API性能"""
    print("🧪 测试API性能...")
    
    # 测试单个翻译
    start_time = time.time()
    for i in range(10):
        response = requests.post(
            "http://localhost:8001/translate",
            json={
                "text": f"Test message {i}",
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
        )
        if response.status_code != 200:
            print(f"❌ 翻译失败: {response.status_code}")
            return
    
    single_time = time.time() - start_time
    print(f"📊 单个翻译: 10次耗时 {single_time:.2f}s, 平均 {single_time/10:.3f}s/次")

def test_batch_performance():
    """测试批量翻译性能"""
    print("🧪 测试批量翻译性能...")
    
    # 批量测试
    batch_size = 32
    test_texts = [f"Batch test text {i}" for i in range(batch_size)]
    
    start_time = time.time()
    response = requests.post(
        "http://localhost:8001/translate/batch",
        json={
            "texts": test_texts,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
    )
    
    if response.status_code == 200:
        batch_time = time.time() - start_time
        print(f"📊 批量翻译: {batch_size}行耗时 {batch_time:.2f}s")
        print(f"📊 批量速度: {batch_size/batch_time:.1f} 行/秒")
        return batch_size/batch_time
    else:
        print(f"❌ 批量翻译失败: {response.status_code}")
        return 0

def test_script_performance():
    """测试脚本性能"""
    print("🧪 测试脚本性能...")
    
    # 创建测试文件
    test_file = create_test_csv(50)  # 先测试50行
    print(f"📄 创建测试文件: {test_file}")
    
    try:
        start_time = time.time()
        
        # 运行超级优化脚本
        import subprocess
        result = subprocess.run([
            "python", "translate_csv_hyper.py", 
            test_file,
            "--batch", "32",
            "--workers", "6"
        ], capture_output=True, text=True, timeout=60)
        
        end_time = time.time()
        
        if result.returncode == 0:
            total_time = end_time - start_time
            print(f"✅ 脚本执行成功: {total_time:.2f}s")
            
            # 解析输出中的速度信息
            if "行/s" in result.stdout:
                import re
                matches = re.findall(r'(\d+\.\d+)行/s', result.stdout)
                if matches:
                    speed = float(matches[-1])
                    print(f"📊 实测速度: {speed:.1f} 行/秒")
                    return speed
        else:
            print(f"❌ 脚本执行失败: {result.stderr}")
            
    except Exception as e:
        print(f"❌ 测试异常: {e}")
    finally:
        # 清理测试文件
        if os.path.exists(test_file):
            os.unlink(test_file)
    
    return 0

def main():
    """主函数"""
    print("🚀 开始性能测试...")
    print("=" * 50)
    
    # 测试API连接
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            print("✅ API服务正常")
        else:
            print("❌ API服务异常")
            return
    except Exception as e:
        print(f"❌ API连接失败: {e}")
        return
    
    # 测试各种性能
    api_speed = test_batch_performance()
    script_speed = test_script_performance()
    
    print("\n" + "=" * 50)
    print("🎯 性能测试总结:")
    print(f"📊 API批量速度: {api_speed:.1f} 行/秒")
    print(f"📊 脚本翻译速度: {script_speed:.1f} 行/秒")
    
    if script_speed > 0:
        if script_speed >= 40:
            print("🎉 优秀！已达到40+行/秒目标")
        elif script_speed >= 20:
            print("👍 良好！速度有明显提升")
        elif script_speed >= 10:
            print("📈 一般！还有优化空间")
        else:
            print("⚠️  较慢！需要进一步优化")

if __name__ == "__main__":
    main()
