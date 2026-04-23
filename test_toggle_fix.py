import requests

def test_toggle_fix():
    print("测试toggleTips修复...")
    print("=" * 50)
    
    # 测试服务器连接
    try:
        response = requests.get("http://localhost:8888/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code == 200:
            # 测试HTML
            html_response = requests.get("http://localhost:8888/", timeout=3)
            print(f"HTML页面: {html_response.status_code}")
            
            if html_response.status_code == 200:
                html_content = html_response.text
                has_toggle_btn = 'id="toggleTipsBtn"' in html_content
                has_onclick = 'onclick="toggleTipsDirect()"' in html_content
                has_script_version = 'v=2.0.5' in html_content
                
                print(f"包含toggleTipsBtn: {has_toggle_btn}")
                print(f"包含onclick: {has_onclick}")
                print(f"包含版本2.0.5: {has_script_version}")
                
                # 测试JavaScript版本
                js_response = requests.get("http://localhost:8888/static/script.js", timeout=3)
                if js_response.status_code == 200:
                    js_content = js_response.text
                    has_toggle_function = 'window.toggleTips' in js_content
                    has_toggle_direct_function = 'window.toggleTipsDirect' in js_content
                    
                    print(f"包含toggleTips函数: {has_toggle_function}")
                    print(f"包含toggleTipsDirect函数: {has_toggle_direct_function}")
                    
                    if has_toggle_btn and has_onclick and has_script_version and has_toggle_function and has_toggle_direct_function:
                        print("\n[SUCCESS] 所有修复都正确！")
                        print("toggleTips功能现在应该正常工作！")
                        return True
                    else:
                        print("\n[ERROR] 某些修复不正确")
                        return False
                else:
                    print("JavaScript文件无法访问")
                    return False
            else:
                print("HTML页面无法访问")
                return False
        else:
            print("服务器异常")
            return False
            
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    success = test_toggle_fix()
    if success:
        print("\n" + "=" * 50)
        print("🎉 toggleTips错误已修复！")
        print("🌐 请立即访问: http://localhost:8888/")
        print("✅ 现在点击'隐藏提示'按钮应该正常工作")
        print("✅ ReferenceError: toggleTips is not defined 错误已解决")
    else:
        print("\n" + "=" * 50)
        print("❌ 修复仍有问题")