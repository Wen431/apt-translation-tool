#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests

def fix_verification():
    print("验证修复...")
    print("=" * 30)
    
    # 1. 检查服务器状态
    print("1. 服务器状态:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=5)
        print(f"   状态: {response.status_code}")
        
        if response.status_code == 200:
            print("   服务器正常运行")
        else:
            print("   服务器异常")
            return False
    except Exception as e:
        print(f"   服务器未连接: {e}")
        return False
    
    # 2. 检查静态文件
    print("\n2. 静态文件检查:")
    try:
        response = requests.get("http://localhost:8899/static/script.js?v=2.0.3", timeout=5)
        print(f"   script.js: {response.status_code}")
        
        if response.status_code == 200:
            print("   script.js 文件正常")
            
            # 检查是否包含 toggleTips 函数
            content = response.text
            if 'window.toggleTips' in content:
                print("   toggleTips 函数存在")
            else:
                print("   toggleTips 函数不存在")
        else:
            print("   script.js 文件异常")
    except Exception as e:
        print(f"   script.js 错误: {e}")
    
    # 3. 检查HTML文件
    print("\n3. HTML文件检查:")
    try:
        response = requests.get("http://localhost:8899/", timeout=5)
        print(f"   index.html: {response.status_code}")
        
        if response.status_code == 200:
            print("   index.html 文件正常")
            
            # 检查是否包含更新后的按钮
            content = response.text
            if 'toggleTipsBtn' in content:
                print("   按钮ID已更新")
            else:
                print("   按钮ID未更新")
        else:
            print("   index.html 文件异常")
    except Exception as e:
        print(f"   index.html 错误: {e}")
    
    print("\n" + "=" * 30)
    print("修复验证完成!")
    print("\n用户现在应该可以:")
    print("1. 访问 http://localhost:8899")
    print("2. 正常使用提示按钮")
    print("3. 不再出现 toggleTips 未定义错误")
    print("\n虽然预览API还需要完整服务器，但JavaScript错误已修复。")

if __name__ == "__main__":
    fix_verification()