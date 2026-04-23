#!/usr/bin/env python3
"""
测试系统API功能
"""
import requests
import time
import os

BASE_URL = "http://localhost:3000"
NLLB_URL = "http://localhost:8001"

def test_system():
    print("=" * 70)
    print("🔍 系统API测试")
    print("=" * 70)
    
    # 1. 测试翻译API
    print("\n【1】测试翻译API")
    print("-" * 70)
    
    test_cases = [
        "Hello world",
        "Good morning",
        "Thank you"
    ]
    
    for text in test_cases:
        try:
            start = time.time()
            response = requests.post(
                f"{BASE_URL}/translate",
                json={"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"✅ {text:20} -> {translated:20} ({elapsed:.1f}s)")
            else:
                print(f"❌ {text} - 状态: {response.status_code}")
        except Exception as e:
            print(f"❌ {text} - 异常: {e}")
    
    # 2. 测试预览API
    print("\n【2】测试预览API")
    print("-" * 70)
    
    test_file = "test_new_english.csv"
    if os.path.exists(test_file):
        try:
            start = time.time()
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": test_file, "preview_rows": 5},
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 预览成功 ({elapsed:.1f}s)")
                print(f"   行数: {data.get('preview_rows', 0)}")
                print(f"   列: {', '.join(data.get('columns', [])[:5])}")
            else:
                print(f"❌ 预览失败: {response.status_code}")
                print(f"   错误: {response.text[:200]}")
        except Exception as e:
            print(f"❌ 预览异常: {e}")
    else:
        print(f"⚠️  文件不存在: {test_file}")
    
    # 3. 测试管线状态
    print("\n【3】测试管线状态API")
    print("-" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 状态API正常")
            print(f"   运行中: {data.get('is_running')}")
            print(f"   进度: {data.get('progress', 0)}%")
            print(f"   输出目录: {data.get('output_dir', 'None')}")
        else:
            print(f"❌ 状态API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 状态API异常: {e}")
    
    # 4. 测试打开文件夹
    print("\n【4】测试打开文件夹API")
    print("-" * 70)
    
    try:
        response = requests.post(f"{BASE_URL}/api/open_folder", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 打开文件夹API正常")
            print(f"   目录: {data.get('output_dir', data.get('path', 'None'))}")
        else:
            print(f"❌ 打开文件夹API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 打开文件夹API异常: {e}")
    
    print("\n" + "=" * 70)
    print("✅ 测试完成")
    print("=" * 70)

if __name__ == "__main__":
    test_system()