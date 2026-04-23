#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import time

def check_immediate():
    print("立即检查当前状态...")
    print("=" * 40)
    
    # 1. 检查8899端口
    print("1. 检查8899端口:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=2)
        print(f"   8899端口: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ 8899端口正常")
            data = response.json()
            print(f"   服务信息: {data['message']}")
        else:
            print("   ❌ 8899端口异常")
    except Exception as e:
        print(f"   ❌ 8899端口无法连接: {e}")
    
    # 2. 检查其他常见端口
    print("\n2. 检查其他端口:")
    other_ports = [8000, 8001, 8002, 8003, 8004, 8898]
    
    for port in other_ports:
        try:
            response = requests.get(f"http://localhost:{port}/health", timeout=2)
            print(f"   端口 {port}: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ⚠️  端口 {port} 也有服务在运行!")
        except:
            print(f"   端口 {port}: 无服务")
    
    # 3. 检查具体的API端点
    print("\n3. 检查API端点:")
    
    # 检查预览API
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 1
        })
        print(f"   /api/preview: {response.status_code}")
        
        if response.status_code == 404:
            print(f"   ❌ 404错误: {response.text}")
        elif response.status_code == 200:
            print("   ✅ 预览API正常")
        else:
            print(f"   ⚠️  其他错误: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 预览API错误: {e}")
    
    # 检查列API
    try:
        response = requests.get("http://localhost:8899/api/columns", params={
            'file_path': 'correct_big_test.csv'
        })
        print(f"   /api/columns: {response.status_code}")
        
        if response.status_code == 404:
            print(f"   ❌ 404错误: {response.text}")
        elif response.status_code == 200:
            print("   ✅ 列API正常")
        else:
            print(f"   ⚠️  其他错误: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 列API错误: {e}")
    
    # 4. 检查文件是否存在
    print("\n4. 检查文件:")
    files = ['correct_big_test.csv', 'big_test.csv', 'test.csv']
    
    for file in files:
        try:
            # 尝试读取文件
            with open(file, 'r', encoding='utf-8') as f:
                first_line = f.readline()
                print(f"   文件 {file}: 存在 (第一行: {first_line[:50]}...)")
        except FileNotFoundError:
            print(f"   文件 {file}: 不存在")
        except Exception as e:
            print(f"   文件 {file}: 读取错误 ({e})")

if __name__ == "__main__":
    check_immediate()