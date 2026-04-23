import requests

def test_static_files():
    print("测试静态文件访问...")
    print("=" * 50)
    
    # 测试HTML页面
    try:
        html_response = requests.get("http://localhost:8888/", timeout=3)
        print(f"HTML页面: {html_response.status_code}")
        if html_response.status_code == 200:
            print("HTML页面访问正常")
        else:
            print(f"HTML页面异常: {html_response.text}")
    except Exception as e:
        print(f"HTML页面连接失败: {e}")
    
    # 测试JavaScript文件
    try:
        js_response = requests.get("http://localhost:8888/static/script.js", timeout=3)
        print(f"JavaScript文件: {js_response.status_code}")
        if js_response.status_code == 200:
            js_content = js_response.text
            print(f"JavaScript文件大小: {len(js_content)} 字符")
            print("JavaScript内容检查:")
            
            has_toggle_tips = 'window.toggleTips' in js_content
            has_toggle_direct = 'window.toggleTipsDirect' in js_content
            has_version = 'SCRIPT_VERSION = ' in js_content
            
            print(f"包含toggleTips函数: {has_toggle_tips}")
            print(f"包含toggleTipsDirect函数: {has_toggle_direct}")
            print(f"包含版本信息: {has_version}")
            
            if has_toggle_tips and has_toggle_direct:
                print("JavaScript文件内容正确")
            else:
                print("JavaScript文件内容有问题")
        else:
            print(f"JavaScript文件异常: {js_response.text}")
    except Exception as e:
        print(f"JavaScript文件连接失败: {e}")
    
    # 测试样式文件
    try:
        css_response = requests.get("http://localhost:8888/static/style.css", timeout=3)
        print(f"CSS文件: {css_response.status_code}")
        if css_response.status_code == 200:
            print("CSS文件访问正常")
        else:
            print(f"CSS文件异常: {css_response.text}")
    except Exception as e:
        print(f"CSS文件连接失败: {e}")

if __name__ == "__main__":
    test_static_files()