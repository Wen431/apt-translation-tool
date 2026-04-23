#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def final_check():
    print("最终系统检查...")
    print("=" * 40)
    
    checks = []
    
    # 1. 检查主页面
    print("1. 主页面检查:")
    try:
        response = requests.get("http://localhost:8899/", timeout=5)
        if response.status_code == 200:
            print("   主页面: 正常")
            checks.append(True)
        else:
            print(f"   主页面: 错误 ({response.status_code})")
            checks.append(False)
    except Exception as e:
        print(f"   主页面: 错误 ({e})")
        checks.append(False)
    
    # 2. 检查静态文件
    print("\n2. 静态文件检查:")
    static_files = [
        ("style.css", "http://localhost:8899/static/style.css"),
        ("script.js", "http://localhost:8899/static/script.js")
    ]
    
    for file_name, url in static_files:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"   {file_name}: 正常")
                checks.append(True)
            else:
                print(f"   {file_name}: 错误 ({response.status_code})")
                checks.append(False)
        except Exception as e:
            print(f"   {file_name}: 错误 ({e})")
            checks.append(False)
    
    # 3. 检查预览API
    print("\n3. 预览API检查:")
    try:
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': 'correct_big_test.csv',
            'preview_rows': 3
        })
        if response.status_code == 200:
            print("   预览API: 正常")
            checks.append(True)
        else:
            print(f"   预览API: 错误 ({response.status_code})")
            checks.append(False)
    except Exception as e:
        print(f"   预览API: 错误 ({e})")
        checks.append(False)
    
    # 4. 检查翻译功能
    print("\n4. 翻译功能检查:")
    try:
        response = requests.post("http://localhost:8899/translate/single", 
                              json={"text": "Hello World"}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            if result.get('is_chinese'):
                print("   翻译功能: 正常")
                checks.append(True)
            else:
                print("   翻译功能: 质量问题")
                checks.append(False)
        else:
            print(f"   翻译功能: 错误 ({response.status_code})")
            checks.append(False)
    except Exception as e:
        print(f"   翻译功能: 错误 ({e})")
        checks.append(False)
    
    # 5. 检查文件管理
    print("\n5. 文件管理检查:")
    try:
        response = requests.get("http://localhost:8899/api/files", timeout=5)
        if response.status_code == 200:
            result = response.json()
            if result.get('total_count', 0) > 0:
                print("   文件管理: 正常")
                checks.append(True)
            else:
                print("   文件管理: 无文件")
                checks.append(True)
        else:
            print(f"   文件管理: 错误 ({response.status_code})")
            checks.append(False)
    except Exception as e:
        print(f"   文件管理: 错误 ({e})")
        checks.append(False)
    
    # 总结
    print("\n" + "=" * 40)
    print("检查结果总结:")
    passed = sum(checks)
    total = len(checks)
    
    print(f"通过检查: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 所有检查通过！系统完全正常")
        print("✅ 静态文件加载正常")
        print("✅ 预览功能正常")
        print("✅ 翻译功能正常")
        print("✅ 文件管理正常")
        print("✅ Web界面正常")
        print("\n所有404错误已修复！")
    else:
        print(f"\n⚠️  有 {total - passed} 个检查失败")
        print("系统仍存在问题需要解决")
    
    return passed == total

if __name__ == "__main__":
    final_check()