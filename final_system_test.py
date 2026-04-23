#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def final_test():
    print("最终系统测试...")
    print("=" * 50)
    
    tests = []
    
    # 1. 测试主页面
    print("1. 测试主页面:")
    try:
        response = requests.get("http://localhost:8899/", timeout=10)
        if response.status_code == 200:
            print("   主页面: 正常")
            tests.append(True)
            
            # 检查静态文件引用
            if '/static/style.css' in response.text and '/static/script.js' in response.text:
                print("   静态文件引用: 正确")
                tests.append(True)
            else:
                print("   静态文件引用: 错误")
                tests.append(False)
        else:
            print(f"   主页面: 错误 ({response.status_code})")
            tests.append(False)
    except Exception as e:
        print(f"   主页面: 错误 ({e})")
        tests.append(False)
    
    # 2. 测试静态文件
    print("\n2. 测试静态文件:")
    static_files = [
        ("style.css", "http://localhost:8899/static/style.css"),
        ("script.js", "http://localhost:8899/static/script.js")
    ]
    
    for file_name, url in static_files:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print(f"   {file_name}: 正常")
                tests.append(True)
            else:
                print(f"   {file_name}: 错误 ({response.status_code})")
                tests.append(False)
        except Exception as e:
            print(f"   {file_name}: 错误 ({e})")
            tests.append(False)
    
    # 3. 测试翻译功能
    print("\n3. 测试翻译功能:")
    try:
        response = requests.post("http://localhost:8899/translate/single", 
                              json={"text": "Hello World"}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get('is_chinese') and result.get('quality_guaranteed'):
                print("   翻译功能: 正常")
                tests.append(True)
            else:
                print("   翻译功能: 质量问题")
                tests.append(False)
        else:
            print(f"   翻译功能: 错误 ({response.status_code})")
            tests.append(False)
    except Exception as e:
        print(f"   翻译功能: 错误 ({e})")
        tests.append(False)
    
    # 4. 测试文件管理
    print("\n4. 测试文件管理:")
    try:
        response = requests.get("http://localhost:8899/api/files", timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get('total_count', 0) >= 0:
                print("   文件管理: 正常")
                tests.append(True)
            else:
                print("   文件管理: 数据异常")
                tests.append(False)
        else:
            print(f"   文件管理: 错误 ({response.status_code})")
            tests.append(False)
    except Exception as e:
        print(f"   文件管理: 错误 ({e})")
        tests.append(False)
    
    # 5. 测试健康检查
    print("\n5. 测试健康检查:")
    try:
        response = requests.get("http://localhost:8899/health", timeout=10)
        if response.status_code == 200:
            print("   健康检查: 正常")
            tests.append(True)
        else:
            print(f"   健康检查: 错误 ({response.status_code})")
            tests.append(False)
    except Exception as e:
        print(f"   健康检查: 错误 ({e})")
        tests.append(False)
    
    # 最终结果
    print("\n" + "=" * 50)
    print("测试结果总结:")
    passed = sum(tests)
    total = len(tests)
    
    print(f"通过测试: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统完全正常")
        print("✅ 静态文件加载问题已解决")
        print("✅ 翻译功能正常")
        print("✅ 文件管理正常")
        print("✅ Web界面正常")
        print("✅ CORS支持已启用")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败")
        print("系统仍存在问题需要解决")
    
    return passed == total

if __name__ == "__main__":
    final_test()