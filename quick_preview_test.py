#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def quick_preview_test():
    print("快速预览API测试...")
    print("=" * 30)
    
    # 测试预览API
    print("测试预览API:")
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'test.csv',
            'preview_rows': 5
        })
        if response.status_code == 200:
            print("预览API: 正常")
            data = response.json()
            print(f"返回数据: {list(data.keys())}")
        else:
            print(f"预览API: 错误 ({response.status_code})")
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"预览API: 错误 ({e})")

if __name__ == "__main__":
    quick_preview_test()