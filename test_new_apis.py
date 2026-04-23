#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import time

def test_apis():
    print("测试新API端点...")
    print("=" * 30)
    
    # 等待服务器启动
    print("等待服务器启动...")
    time.sleep(2)
    
    # 测试新的columns API
    print("1. 测试 /api/columns:")
    try:
        response = requests.get("http://localhost:8899/api/columns", params={
            'file_path': 'correct_big_test.csv'
        })
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   /api/columns: 正常")
            print(f"   文件: {data['file_path']}")
            print(f"   列数: {len(data['columns'])}")
            print(f"   总行数: {data['total_rows']}")
            print(f"   列名: {data['columns']}")
        else:
            print(f"   /api/columns: 错误 ({response.status_code})")
            print(f"   错误: {response.text}")
    except Exception as e:
        print(f"   /api/columns: 错误 ({e})")
    
    # 测试preview API只获取列信息
    print("\n2. 测试 /api/preview (仅列信息):")
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 0
        })
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   /api/preview(列信息): 正常")
            print(f"   文件: {data['file_path']}")
            print(f"   列数: {len(data['columns'])}")
            print(f"   总行数: {data['total_rows']}")
        else:
            print(f"   /api/preview: 错误 ({response.status_code})")
            print(f"   错误: {response.text}")
    except Exception as e:
        print(f"   /api/preview: 错误 ({e})")
    
    # 测试preview API获取数据
    print("\n3. 测试 /api/preview (获取数据):")
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 3
        })
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   /api/preview(数据): 正常")
            print(f"   文件: {data['file_path']}")
            print(f"   列数: {len(data['selected_columns'])}")
            print(f"   数据行数: {len(data['sample_data'])}")
        else:
            print(f"   /api/preview: 错误 ({response.status_code})")
            print(f"   错误: {response.text}")
    except Exception as e:
        print(f"   /api/preview: 错误 ({e})")

if __name__ == "__main__":
    test_apis()