#!/usr/bin/env python3
"""
测试优化版性能
"""
import requests
import time
import os

BASE_URL = "http://localhost:3000"

def test_optimized():
    print("=" * 70)
    print("🔍 优化版性能测试")
    print("=" * 70)
    
    # 1. 测试预览速度
    print("\n【1】预览速度测试")
    print("-" * 70)
    
    test_file = "test_new_english.csv"
    
    if os.path.exists(test_file):
        print(f"测试文件: {test_file}")
        print(f"文件大小: {os.path.getsize(test_file) / 1024:.2f} KB")
        
        start = time.time()
        response = requests.get(
            f"{BASE_URL}/api/preview",
            params={"file_path": test_file, "preview_rows": 10},
            timeout=10
        )
        elapsed = time.time() - start
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 预览成功")
            print(f"   响应时间: {elapsed:.3f}秒")
            print(f"   预览行数: {data.get('preview_rows', 0)}")
            print(f"   总行数: {data.get('total_rows', 0)}")
            
            if elapsed < 1.0:
                print(f"   ✅ 响应优秀 (< 1秒)")
            elif elapsed < 2.0:
                print(f"   ✅ 响应良好 (< 2秒)")
            else:
                print(f"   ⚠️  响应较慢")
        else:
            print(f"❌ 预览失败: {response.status_code}")
    else:
        print(f"⚠️  文件不存在")
    
    # 2. 测试输出目录
    print("\n【2】输出目录测试")
    print("-" * 70)
    
    try:
        response = requests.post(f"{BASE_URL}/api/open_folder", timeout=5)
        if response.status_code == 200:
            data = response.json()
            output_dir = data.get('output_dir', data.get('path', 'None'))
            print(f"✅ 打开文件夹API正常")
            print(f"   输出目录: {output_dir}")
            
            if os.path.exists(output_dir):
                files = [f for f in os.listdir(output_dir) if f.endswith('.csv')]
                print(f"   文件数量: {len(files)}")
                if files:
                    print(f"   最新文件: {files[-1]}")
            else:
                print(f"   ⚠️  目录不存在")
        else:
            print(f"❌ API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ API异常: {e}")
    
    # 3. 测试管线状态
    print("\n【3】管线状态测试")
    print("-" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            output_dir = data.get('output_dir', data.get('last_output_dir', 'None'))
            print(f"✅ 管线状态API正常")
            print(f"   运行状态: {data.get('is_running')}")
            print(f"   进度: {data.get('progress', 0)}%")
            print(f"   输出目录: {output_dir}")
        else:
            print(f"❌ API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ API异常: {e}")
    
    print("\n" + "=" * 70)
    print("✅ 优化测试完成")
    print("=" * 70)

if __name__ == "__main__":
    test_optimized()