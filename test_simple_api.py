#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests

def test_simple_api():
    print("测试简单API...")
    
    try:
        response = requests.get("http://localhost:8899/health", timeout=5)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"成功: {data}")
            
            # 测试API端点
            api_response = requests.get("http://localhost:8899/api/test", timeout=5)
            print(f"API测试: {api_response.status_code}")
            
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
    test_simple_api()