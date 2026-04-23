#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests
import subprocess
import json
import time

def check_processes():
    print("检查端口占用情况...")
    print("=" * 40)
    
    try:
        # 检查8899端口占用
        result = subprocess.run(['netstat', '-ano', '|', 'findstr', ':8899'], 
                              capture_output=True, text=True, shell=True)
        print("8899端口占用情况:")
        if result.stdout:
            print(result.stdout)
        else:
            print("没有找到8899端口占用")
    except Exception as e:
        print(f"检查端口占用失败: {e}")

def check_all_apis():
    print("\n检查所有API端点...")
    print("=" * 40)
    
    # 测试所有可能的API端点
    endpoints = [
        ("health", "GET", "http://localhost:8899/health", {}),
        ("files", "GET", "http://localhost:8899/api/files", {}),
        ("columns", "GET", "http://localhost:8899/api/columns", {"file_path": "correct_big_test.csv"}),
        ("preview_info", "GET", "http://localhost:8899/api/preview", {"file_path": "correct_big_test.csv", "preview_rows": 0}),
        ("preview_data", "GET", "http://localhost:8899/api/preview", {"file_path": "correct_big_test.csv", "preview_rows": 3}),
    ]
    
    for name, method, url, params in endpoints:
        try:
            if method == "GET":
                response = requests.get(url, params=params, timeout=5)
            else:
                response = requests.post(url, json=params, timeout=5)
            
            print(f"{name}: {response.status_code}")
            if response.status_code != 200:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"{name}: 错误 ({e})")

def check_server_consistency():
    print("\n检查服务器一致性...")
    print("=" * 40)
    
    # 多次测试同一个API
    for i in range(3):
        try:
            response = requests.get("http://localhost:8899/api/columns", 
                                  params={"file_path": "correct_big_test.csv"}, 
                                  timeout=3)
            print(f"第{i+1}次测试: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  列数: {len(data['columns'])}")
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"第{i+1}次测试: 错误 ({e})")
        time.sleep(1)

def simulate_browser_request():
    print("\n模拟浏览器请求...")
    print("=" * 40)
    
    # 模拟浏览器可能请求的URL
    test_urls = [
        "http://localhost:8899/api/columns?file_path=correct_big_test.csv",
        "http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=10",
        "http://localhost:8899/api/columns?file_path=nonexistent.csv",
        "http://localhost:8899/api/preview?file_path=nonexistent.csv",
    ]
    
    for url in test_urls:
        try:
            print(f"测试URL: {url}")
            response = requests.get(url, timeout=5)
            print(f"  状态码: {response.status_code}")
            if response.status_code == 404:
                print(f"  404错误: {response.text}")
            elif response.status_code != 200:
                print(f"  其他错误: {response.text}")
            else:
                print("  正常")
            print("-" * 20)
        except Exception as e:
            print(f"  连接错误: {e}")
            print("-" * 20)

def check_javascript_file():
    print("\n检查JavaScript文件...")
    print("=" * 40)
    
    try:
        # 读取JavaScript文件
        with open('static/script.js', 'r', encoding='utf-8') as f:
            js_content = f.read()
        
        # 检查是否包含正确的API端点
        if '/api/columns' in js_content:
            print("✅ JavaScript包含 /api/columns 端点")
        else:
            print("❌ JavaScript缺少 /api/columns 端点")
            
        if '/api/preview' in js_content:
            print("✅ JavaScript包含 /api/preview 端点")
        else:
            print("❌ JavaScript缺少 /api/preview 端点")
            
        # 查找预览函数
        if 'window.previewFile' in js_content:
            print("✅ 包含 previewFile 函数")
        else:
            print("❌ 缺少 previewFile 函数")
            
    except Exception as e:
        print(f"读取JavaScript文件失败: {e}")

def main():
    print("深度调查404错误...")
    print("=" * 50)
    
    check_processes()
    check_all_apis()
    check_server_consistency()
    simulate_browser_request()
    check_javascript_file()
    
    print("\n" + "=" * 50)
    print("调查完成!")

if __name__ == "__main__":
    main()