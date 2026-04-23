#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import webbrowser

def test_preview_functionality():
    print("测试预览功能...")
    print("=" * 50)
    
    # 1. 检查服务器状态
    print("1. 服务器状态检查:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=3)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            print("   [OK] 服务器正常运行")
        else:
            print("   [ERROR] 服务器异常")
            return False
    except Exception as e:
        print(f"   [ERROR] 连接失败: {e}")
        return False
    
    # 2. 检查静态文件
    print("\n2. 静态文件检查:")
    
    # 检查HTML
    try:
        response = requests.get("http://localhost:8899/", timeout=3)
        print(f"   index.html: {response.status_code}")
        if response.status_code == 200:
            html_content = response.text
            if 'id="toggleTipsBtn"' in html_content:
                print("   [OK] HTML包含修复后的按钮ID")
            else:
                print("   [ERROR] HTML不包含修复后的按钮ID")
                
            if 'onclick="toggleTipsDirect()"' in html_content:
                print("   [OK] HTML包含onclick事件")
            else:
                print("   [ERROR] HTML不包含onclick事件")
        else:
            print("   [ERROR] HTML文件异常")
    except Exception as e:
        print(f"   [ERROR] HTML错误: {e}")
    
    # 检查script.js
    try:
        response = requests.get("http://localhost:8899/static/script.js", timeout=3)
        print(f"   script.js: {response.status_code}")
        if response.status_code == 200:
            js_content = response.text
            if 'window.toggleTips' in js_content:
                print("   ✅ JavaScript包含toggleTips函数")
            else:
                print("   ❌ JavaScript不包含toggleTips函数")
                
            if 'DOMContentLoaded' in js_content:
                print("   ✅ JavaScript包含DOMContentLoaded监听器")
            else:
                print("   ❌ JavaScript不包含DOMContentLoaded监听器")
                
            if 'toggleTipsDirect' in js_content:
                print("   ✅ JavaScript包含toggleTipsDirect函数")
            else:
                print("   ❌ JavaScript不包含toggleTipsDirect函数")
        else:
            print("   ❌ script.js文件异常")
    except Exception as e:
        print(f"   ❌ script.js错误: {e}")
    
    # 3. 尝试打开网页
    print("\n3. 网页访问:")
    try:
        print("   正在打开网页...")
        webbrowser.open("http://localhost:8899/")
        print("   ✅ 网页已打开，请在浏览器中测试预览点击功能")
        return True
    except Exception as e:
        print(f"   ❌ 无法打开网页: {e}")
        return False

if __name__ == "__main__":
    success = test_preview_functionality()
    if success:
        print("\n" + "=" * 50)
        print("测试完成！请在浏览器中:")
        print("1. 打开 http://localhost:8899/")
        print("2. 点击'隐藏提示'按钮测试toggleTips功能")
        print("3. 尝试预览功能")
        print("4. 检查浏览器控制台是否有错误信息")
    else:
        print("\n" + "=" * 50)
        print("测试失败，请检查服务器配置")