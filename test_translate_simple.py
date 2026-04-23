#!/usr/bin/env python3
"""
直接测试翻译管线
"""
import requests
import time
import os

BASE_URL = "http://localhost:3000"

def test_translate():
    print("=" * 70)
    print("🔍 直接测试翻译管线")
    print("=" * 70)
    
    # 测试翻译API
    print("\n【1】测试翻译API")
    print("-" * 70)
    
    test_texts = [
        "Hello world",
        "Good morning"
    ]
    
    for text in test_texts:
        print(f"翻译: {text}")
        try:
            response = requests.post(
                f"{BASE_URL}/translate",
                json={"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"  -> {translated}")
            else:
                print(f"  ❌ 失败: {response.status_code}")
        except Exception as e:
            print(f"  ❌ 异常: {e}")
        print()
    
    # 测试预览API
    print("\n【2】测试预览小文件")
    print("-" * 70)
    
    test_file = "test_small.csv"
    if os.path.exists(test_file):
        print(f"预览文件: {test_file}")
        try:
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": test_file, "preview_rows": 3},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"  ✅ 成功!")
                print(f"  行数: {data.get('preview_rows', 0)}")
                print(f"  列: {', '.join(data.get('columns', []))}")
            else:
                print(f"  ❌ 失败: {response.status_code}")
        except Exception as e:
            print(f"  ❌ 异常: {e}")
    else:
        print(f"  ⚠️  文件不存在: {test_file}")
    
    # 测试启动翻译管线
    print("\n【3】测试启动翻译管线")
    print("-" * 70)
    
    try:
        print("启动翻译任务...")
        payload = {
            "columns": ["subject", "content"],
            "trim_length": 325,
            "translate_mode": "新建列(_zh)",
            "backend": "nllb",
            "use_cluster": False,
            "use_long_sender": False,
            "use_rules": False,
            "do_split": False,
            "file_paths": [test_file] if os.path.exists(test_file) else []
        }
        
        response = requests.post(
            f"{BASE_URL}/api/run",
            json=payload,
            timeout=10
        )
        
        print(f"  状态: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  响应: {data}")
        else:
            print(f"  ❌ 失败: {response.text}")
    except Exception as e:
        print(f"  ❌ 异常: {e}")
    
    # 等待并检查状态
    print("\n【4】等待5秒后检查状态")
    print("-" * 70)
    
    time.sleep(5)
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"  运行中: {data.get('is_running')}")
            print(f"  进度: {data.get('progress', 0)}%")
            print(f"  日志:")
            for log in data.get('logs', [])[-5:]:
                print(f"    - {log.get('message', '')}")
        else:
            print(f"  ❌ 状态API失败: {response.status_code}")
    except Exception as e:
        print(f"  ❌ 异常: {e}")
    
    print("\n" + "=" * 70)
    print("✅ 测试完成")
    print("=" * 70)

if __name__ == "__main__":
    test_translate()