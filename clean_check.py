#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import time

def check_clean():
    print("立即检查当前状态...")
    print("=" * 40)
    
    # 1. 检查8899端口
    print("1. 检查8899端口:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=2)
        print(f"   8899端口: {response.status_code}")
        
        if response.status_code == 200:
            print("   8899端口正常")
            data = response.json()
            print(f"   服务信息: {data['message']}")
        else:
            print("   8899端口异常")
    except Exception as e:
        print(f"   8899端口无法连接: {e}")
    
    # 2. 检查具体的API端点
    print("\n2. 检查API端点:")
    
    # 检查预览API
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 1
        })
        print(f"   /api/preview: {response.status_code}")
        
        if response.status_code == 404:
            print(f"   404错误: {response.text}")
        elif response.status_code == 200:
            print("   预览API正常")
        else:
            print(f"   其他错误: {response.status_code}")
    except Exception as e:
        print(f"   预览API错误: {e}")
    
    # 检查列API
    try:
        response = requests.get("http://localhost:8899/api/columns", params={
            'file_path': 'correct_big_test.csv'
        })
        print(f"   /api/columns: {response.status_code}")
        
        if response.status_code == 404:
            print(f"   404错误: {response.text}")
        elif response.status_code == 200:
            print("   列API正常")
        else:
            print(f"   其他错误: {response.status_code}")
    except Exception as e:
        print(f"   列API错误: {e}")

if __name__ == "__main__":
    check_clean()