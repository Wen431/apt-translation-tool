#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

def simple_test():
    print("简单预览API测试...")
    print("=" * 25)
    
    try:
        # 测试预览API - 使用不存在的文件
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'nonexistent.csv',
            'preview_rows': 5
        })
        
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print("预览API: 正常响应")
            data = response.json()
            print(f"响应键: {list(data.keys())}")
        elif response.status_code == 404:
            print("预览API: 文件不存在 (预期行为)")
        else:
            print(f"预览API: 其他错误 ({response.status_code})")
            print(f"响应: {response.text[:200]}")
            
    except Exception as e:
        print(f"预览API: 连接错误 ({e})")

if __name__ == "__main__":
    simple_test()