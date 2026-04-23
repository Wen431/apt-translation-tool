#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def check_server():
    print("检查服务器状态...")
    print("=" * 30)
    
    # 检查服务器是否运行
    print("1. 检查服务器连接:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=3)
        if response.status_code == 200:
            print("   服务器: 正常运行")
            health_data = response.json()
            print(f"   服务名称: {health_data['message']}")
            print(f"   翻译速度: {health_data['speed']}")
        else:
            print(f"   服务器: 异常 ({response.status_code})")
            return
    except Exception as e:
        print(f"   服务器: 未连接 ({e})")
        return
    
    # 检查预览API是否存在
    print("\n2. 检查预览API:")
    try:
        response = requests.get("http://localhost:8899/api/preview", timeout=3)
        print(f"   预览API状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   预览API: 正常")
        elif response.status_code == 404:
            print("   预览API: 未找到 (端点不存在)")
        else:
            print(f"   预览API: 其他错误 ({response.status_code})")
            print(f"   错误信息: {response.text}")
    except Exception as e:
        print(f"   预览API: 连接错误 ({e})")
    
    # 检查所有API端点
    print("\n3. 检查所有API端点:")
    endpoints = [
        ("health", "GET", "http://localhost:8899/health"),
        ("files", "GET", "http://localhost:8899/api/files"),
        ("preview", "GET", "http://localhost:8899/api/preview"),
        ("translate_single", "POST", "http://localhost:8899/translate/single"),
        ("translate_batch", "POST", "http://localhost:8899/translate/batch"),
        ("test_comprehensive", "POST", "http://localhost:8899/test/comprehensive")
    ]
    
    for name, method, url in endpoints:
        try:
            if method == "GET":
                response = requests.get(url, timeout=3)
            else:
                response = requests.post(url, json={"text": "test"}, timeout=3)
            
            status = "正常" if response.status_code == 200 else "异常"
            print(f"   {name}: {status} ({response.status_code})")
        except Exception as e:
            print(f"   {name}: 错误 ({e})")

if __name__ == "__main__":
    check_server()