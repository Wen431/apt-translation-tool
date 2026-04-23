#!/usr/bin/env python3
# -*- coding: utf-8 """

import requests

def final_verification():
    print("最终验证...")
    print("=" * 30)
    
    # 1. 检查版本号
    print("1. 检查静态文件版本:")
    try:
        # 检查script.js是否包含版本号
        response = requests.get("http://localhost:8899/static/script.js")
        if response.status_code == 200:
            script_content = response.text
            if 'SCRIPT_VERSION' in script_content:
                print("   script.js: 包含版本号")
            else:
                print("   script.js: 不包含版本号")
            
            if 'checkAPIAvailability' in script_content:
                print("   script.js: 包含调试函数")
            else:
                print("   script.js: 不包含调试函数")
        else:
            print(f"   script.js: 无法访问 ({response.status_code})")
    except Exception as e:
        print(f"   script.js: 错误 ({e})")
    
    # 2. 检查HTML是否包含版本参数
    print("\n2. 检查HTML版本参数:")
    try:
        response = requests.get("http://localhost:8899/")
        if response.status_code == 200:
            html_content = response.text
            if 'script.js?v=2.0.1' in html_content:
                print("   index.html: 包含版本参数")
            else:
                print("   index.html: 不包含版本参数")
        else:
            print(f"   index.html: 无法访问 ({response.status_code})")
    except Exception as e:
        print(f"   index.html: 错误 ({e})")
    
    # 3. 检查调试按钮
    print("\n3. 检查调试按钮:")
    try:
        response = requests.get("http://localhost:8899/")
        if response.status_code == 200:
            if 'checkAPIAvailability' in response.text and '检查API' in response.text:
                print("   调试按钮: 已添加")
            else:
                print("   调试按钮: 未找到")
        else:
            print(f"   调试按钮: 无法访问 ({response.status_code})")
    except Exception as e:
        print(f"   调试按钮: 错误 ({e})")
    
    # 4. 验证API功能
    print("\n4. 验证API功能:")
    
    # 测试列API
    try:
        response = requests.get("http://localhost:8899/api/columns", params={"file_path": "correct_big_test.csv"})
        print(f"   列API: {response.status_code}")
    except Exception as e:
        print(f"   列API: 错误 ({e})")
    
    # 测试预览API
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 1
        })
        print(f"   预览API: {response.status_code}")
    except Exception as e:
        print(f"   预览API: 错误 ({e})")

if __name__ == "__main__":
    final_verification()