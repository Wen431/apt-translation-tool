#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def quick_check():
    print("快速检查...")
    print("=" * 30)
    
    # 1. 检查服务器状态
    print("1. 服务器状态:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=3)
        print(f"   状态: {response.status_code}")
        if response.status_code == 200:
            print("   服务器正常运行")
        else:
            print("   服务器异常")
    except Exception as e:
        print(f"   服务器未连接: {e}")
    
    # 2. 检查关键API
    print("\n2. 关键API检查:")
    
    # 检查columns API
    try:
        response = requests.get("http://localhost:8899/api/columns", params={"file_path": "correct_big_test.csv"})
        print(f"   /api/columns: {response.status_code}")
    except Exception as e:
        print(f"   /api/columns: 错误 ({e})")
    
    # 检查preview API
    try:
        response = requests.get("http://localhost:8899/api/preview", params={"file_path": "correct_big_test.csv", "preview_rows": 3})
        print(f"   /api/preview: {response.status_code}")
    except Exception as e:
        print(f"   /api/preview: 错误 ({e})")
    
    # 3. 检查可能的错误URL
    print("\n3. 检查可能的错误URL:")
    
    # 测试没有参数的请求
    try:
        response = requests.get("http://localhost:8899/api/columns")
        print(f"   /api/columns (无参数): {response.status_code}")
    except Exception as e:
        print(f"   /api/columns (无参数): 错误 ({e})")
    
    try:
        response = requests.get("http://localhost:8899/api/preview")
        print(f"   /api/preview (无参数): {response.status_code}")
    except Exception as e:
        print(f"   /api/preview (无参数): 错误 ({e})")

if __name__ == "__main__":
    quick_check()