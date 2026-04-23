#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests
import time

def emergency_check():
    print("紧急状态检查...")
    print("=" * 30)
    
    # 1. 检查服务器是否运行
    print("1. 服务器状态:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=2)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   服务: {data['message']}")
            print("   ✅ 服务器正常运行")
        else:
            print(f"   ❌ 服务器异常 ({response.status_code})")
    except Exception as e:
        print(f"   ❌ 服务器未连接: {e}")
    
    # 2. 检查API端点
    print("\n2. API端点检查:")
    
    # 检查列API
    try:
        response = requests.get("http://localhost:8899/api/columns", params={"file_path": "correct_big_test.csv"})
        print(f"   列API: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ 列API正常")
        else:
            print(f"   ❌ 列API异常: {response.text}")
    except Exception as e:
        print(f"   ❌ 列API错误: {e}")
    
    # 检查预览API
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 1
        })
        print(f"   预览API: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ 预览API正常")
        else:
            print(f"   ❌ 预览API异常: {response.text}")
    except Exception as e:
        print(f"   ❌ 预览API错误: {e}")
    
    # 3. 检查响应头
    print("\n3. 响应头检查:")
    try:
        response = requests.get("http://localhost:8899/health")
        headers = dict(response.headers)
        for key, value in headers.items():
            print(f"   {key}: {value}")
    except Exception as e:
        print(f"   无法获取响应头: {e}")

if __name__ == "__main__":
    emergency_check()