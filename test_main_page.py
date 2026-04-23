#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def test_main_page():
    print("测试主页面加载...")
    print("=" * 40)
    
    # 测试主页面
    print("1. 测试主页面:")
    try:
        response = requests.get("http://localhost:8899/")
        if response.status_code == 200:
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            print(f"   内容类型: {response.headers.get('content-type', '未知')}")
            
            # 检查是否包含正确的静态文件引用
            if '/static/style.css' in response.text:
                print("   ✅ 包含正确的CSS引用")
            else:
                print("   ❌ 缺少CSS引用")
                
            if '/static/script.js' in response.text:
                print("   ✅ 包含正确的JS引用")
            else:
                print("   ❌ 缺少JS引用")
                
            print("   主页面正常")
        else:
            print(f"   主页面访问失败: {response.status_code}")
            print(f"   响应: {response.text[:500]}")
    except Exception as e:
        print(f"   主页面错误: {e}")
    
    # 测试静态文件通过主页面引用
    print("\n2. 测试静态文件引用:")
    
    # 测试CSS文件
    try:
        response = requests.get("http://localhost:8899/static/style.css")
        if response.status_code == 200:
            print("   CSS文件引用正确")
        else:
            print(f"   CSS文件引用错误: {response.status_code}")
    except Exception as e:
        print(f"   CSS文件引用错误: {e}")
    
    # 测试JS文件
    try:
        response = requests.get("http://localhost:8899/static/script.js")
        if response.status_code == 200:
            print("   JS文件引用正确")
        else:
            print(f"   JS文件引用错误: {response.status_code}")
    except Exception as e:
        print(f"   JS文件引用错误: {e}")

if __name__ == "__main__":
    test_main_page()