#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def test_api():
    print("简单API测试...")
    print("=" * 30)
    
    try:
        # 最简单的健康检查
        response = requests.get("http://localhost:8899/health", timeout=5)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code == 200:
            print("服务器运行正常")
            
            # 测试预览API
            response = requests.get("http://localhost:8899/api/preview", params={
                'file_path': 'correct_big_test.csv',
                'preview_rows': 3
            })
            print(f"预览API: {response.status_code}")
            
            if response.status_code == 200:
                print("预览API正常工作")
                return True
            else:
                print(f"预览API错误: {response.text}")
                return False
        else:
            print("服务器异常")
            return False
            
    except Exception as e:
        print(f"连接错误: {e}")
        return False

if __name__ == "__main__":
    test_api()