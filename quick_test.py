#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def quick_test():
    print("快速测试...")
    
    try:
        response = requests.get("http://localhost:8899/health", timeout=3)
        print(f"服务器状态: {response.status_code}")
        
        if response.status_code == 200:
            print("服务器正常运行")
            data = response.json()
            print(f"服务信息: {data['message']}")
            
            # 测试API
            api_response = requests.get("http://localhost:8899/api/columns", params={"file_path": "correct_big_test.csv"})
            print(f"API状态: {api_response.status_code}")
            
            if api_response.status_code == 200:
                print("API正常工作!")
                return True
            else:
                print("API有问题")
                return False
        else:
            print("服务器异常")
            return False
            
    except Exception as e:
        print(f"连接错误: {e}")
        return False

if __name__ == "__main__":
    quick_test()