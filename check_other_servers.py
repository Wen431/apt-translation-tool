#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests
import socket

def check_ports():
    print("检查其他可能的端口...")
    print("=" * 40)
    
    # 检查常见的服务器端口
    ports_to_check = [8000, 8001, 8002, 8003, 8004, 8899, 8005]
    
    for port in ports_to_check:
        try:
            # 检查端口是否被占用
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            sock.close()
            
            if result == 0:
                print(f"端口 {port} 被占用")
                
                # 尝试访问该端点的健康检查
                try:
                    response = requests.get(f"http://localhost:{port}/health", timeout=2)
                    print(f"  端口 {port}: 健康检查 {response.status_code}")
                except:
                    print(f"  端口 {port}: 无法访问健康检查")
            else:
                print(f"端口 {port}: 未占用")
                
        except Exception as e:
            print(f"检查端口 {port} 时出错: {e}")

def check_file_path_issue():
    print("\n检查文件路径问题...")
    print("=" * 40)
    
    # 测试不同的文件路径
    test_paths = [
        "correct_big_test.csv",
        "./correct_big_test.csv",
        "c:/Users/Core/Desktop/son_of_student_C/correct_big_test.csv",
        "/correct_big_test.csv"
    ]
    
    for path in test_paths:
        try:
            response = requests.get("http://localhost:8899/api/preview", params={
                'file_path': path,
                'preview_rows': 1
            })
            print(f"路径 '{path}': {response.status_code}")
            
            if response.status_code == 404:
                print(f"  404错误: {response.text}")
                
        except Exception as e:
            print(f"路径 '{path}': 错误 ({e})")

def check_browser_caching():
    print("\n检查浏览器缓存问题...")
    print("=" * 40)
    
    # 添加随机参数防止缓存
    import time
    
    timestamp = int(time.time())
    params = {
        'file_path': 'correct_big_test.csv',
        'preview_rows': 3,
        'timestamp': timestamp
    }
    
    try:
        response = requests.get("http://localhost:8899/api/preview", params=params)
        print(f"带时间戳请求: {response.status_code}")
        
        if response.status_code == 200:
            print("缓存请求正常")
        else:
            print(f"缓存请求错误: {response.text}")
            
    except Exception as e:
        print(f"缓存请求错误: {e}")

def main():
    check_ports()
    check_file_path_issue()
    check_browser_caching()
    
    print("\n" + "=" * 40)
    print("检查完成!")

if __name__ == "__main__":
    main()