#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import urllib.parse

def test_full_path():
    print("测试完整文件路径...")
    print("=" * 40)
    
    # 模拟浏览器传递的完整路径
    full_path = r"c:\Users\Core\Desktop\son_of_student_C\correct_big_test.csv"
    
    encoded_path = urllib.parse.quote(full_path)
    url = f"http://localhost:8899/api/columns?file_path={encoded_path}"
    
    print(f"完整路径: {full_path}")
    print(f"编码路径: {encoded_path}")
    print(f"请求URL: {url}")
    print()
    
    try:
        response = requests.get(url, timeout=5)
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"成功! 列数: {len(data.get('columns', []))}")
        elif response.status_code == 404:
            print(f"404错误! 这就是问题所在!")
            print(f"错误信息: {response.text}")
        else:
            print(f"其他错误: {response.text}")
    except Exception as e:
        print(f"请求异常: {e}")
    
    # 测试相对路径
    print("\n测试相对路径:")
    relative_path = "correct_big_test.csv"
    url2 = f"http://localhost:8899/api/columns?file_path={relative_path}"
    
    try:
        response = requests.get(url2, timeout=5)
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("相对路径: 成功")
        else:
            print(f"相对路径: 失败 ({response.status_code})")
    except Exception as e:
        print(f"相对路径: 异常 ({e})")

if __name__ == "__main__":
    test_full_path()