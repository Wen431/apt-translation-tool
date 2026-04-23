#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests

def check_current_server():
    print("检查当前服务器状态...")
    print("=" * 40)
    
    # 1. 检查服务器是否运行
    print("1. 服务器连接:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=3)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   服务器正在运行")
        else:
            print("   服务器响应异常")
            return False
    except Exception as e:
        print(f"   服务器未连接: {e}")
        return False
    
    # 2. 检查静态文件
    print("\n2. 静态文件检查:")
    
    # 检查HTML
    try:
        response = requests.get("http://localhost:8899/", timeout=3)
        print(f"   index.html: {response.status_code}")
        
        if response.status_code == 200:
            html_content = response.text
            if 'toggleTipsBtn' in html_content:
                print("   HTML包含修复后的按钮ID")
            else:
                print("   HTML不包含修复后的按钮ID")
        else:
            print("   HTML文件异常")
    except Exception as e:
        print(f"   HTML错误: {e}")
    
    # 检查script.js
    try:
        response = requests.get("http://localhost:8899/static/script.js", timeout=3)
        print(f"   script.js: {response.status_code}")
        
        if response.status_code == 200:
            js_content = response.text
            if 'window.toggleTips' in js_content:
                print("   JavaScript包含toggleTips函数")
            else:
                print("   JavaScript不包含toggleTips函数")
                
            if 'DOMContentLoaded' in js_content:
                print("   JavaScript包含DOMContentLoaded监听器")
            else:
                print("   JavaScript不包含DOMContentLoaded监听器")
        else:
            print("   script.js文件异常")
    except Exception as e:
        print(f"   script.js错误: {e}")
    
    # 3. 检查版本参数
    print("\n3. 版本检查:")
    try:
        response = requests.get("http://localhost:8899/static/script.js?v=2.0.3", timeout=3)
        print(f"   script.js?v=2.0.3: {response.status_code}")
    except Exception as e:
        print(f"   版本检查错误: {e}")
    
    print("\n" + "=" * 40)
    print("如果服务器运行但文件不正确，需要重启服务器")
    print("或者用户可能访问的是其他端口或服务器")

if __name__ == "__main__":
    check_current_server()