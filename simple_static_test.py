#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def test_static():
    print("测试静态文件访问...")
    print("=" * 40)
    
    # 测试style.css
    print("1. 测试style.css:")
    try:
        response = requests.get("http://localhost:8899/static/style.css")
        if response.status_code == 200:
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            print(f"   内容类型: {response.headers.get('content-type', '未知')}")
            print("   style.css 可访问")
        else:
            print(f"   style.css 访问失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
    except Exception as e:
        print(f"   style.css 错误: {e}")
    
    # 测试script.js
    print("\n2. 测试script.js:")
    try:
        response = requests.get("http://localhost:8899/static/script.js")
        if response.status_code == 200:
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            print(f"   内容类型: {response.headers.get('content-type', '未知')}")
            print("   script.js 可访问")
        else:
            print(f"   script.js 访问失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
    except Exception as e:
        print(f"   script.js 错误: {e}")
    
    # 测试index.html
    print("\n3. 测试index.html:")
    try:
        response = requests.get("http://localhost:8899/static/index.html")
        if response.status_code == 200:
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            print(f"   内容类型: {response.headers.get('content-type', '未知')}")
            print("   index.html 可访问")
        else:
            print(f"   index.html 访问失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
    except Exception as e:
        print(f"   index.html 错误: {e}")

if __name__ == "__main__":
    test_static()