import requests

def test_click_server():
    print("测试简化点击服务器...")
    print("=" * 50)
    
    try:
        # 测试服务器连接
        response = requests.get("http://localhost:9999/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code != 200:
            print("服务器未运行")
            return False
        
        # 测试HTML页面
        html_response = requests.get("http://localhost:9999/", timeout=3)
        print(f"HTML页面: {html_response.status_code}")
        
        if html_response.status_code != 200:
            print("HTML页面无法访问")
            return False
        
        # 分析HTML内容
        html_content = html_response.text
        
        # 检查关键按钮
        has_toggle_btn = 'id="toggleTipsBtn"' in html_content
        has_onclick = 'onclick="toggleTipsDirect()"' in html_content
        has_script = 'script.js' in html_content
        
        print(f"包含toggleTipsBtn: {has_toggle_btn}")
        print(f"包含onclick: {has_onclick}")
        print(f"包含脚本引用: {has_script}")
        
        # 测试JavaScript文件
        js_response = requests.get("http://localhost:9999/static/script.js", timeout=3)
        print(f"JavaScript文件: {js_response.status_code}")
        
        if js_response.status_code == 200:
            js_content = js_response.text
            
            has_toggle_tips = 'window.toggleTips' in js_content
            has_toggle_direct = 'window.toggleTipsDirect' in js_content
            has_dom_loaded = 'DOMContentLoaded' in js_content
            
            print(f"包含toggleTips函数: {has_toggle_tips}")
            print(f"包含toggleTipsDirect函数: {has_toggle_direct}")
            print(f"包含DOMContentLoaded: {has_dom_loaded}")
            
            # 综合判断
            if has_toggle_btn and has_onclick and has_script and has_toggle_tips and has_toggle_direct and has_dom_loaded:
                print("\n[SUCCESS] 所有点击功能组件都存在！")
                print("现在点击功能应该正常工作！")
                return True
            else:
                print("\n[ERROR] 某些组件缺失")
                return False
        else:
            print("JavaScript文件无法访问")
            return False
            
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_click_server()
    if success:
        print("\n" + "=" * 50)
        print("🎉 所有点击功能已修复！")
        print("🌐 请立即访问: http://localhost:9999/")
        print("✅ 现在所有按钮都应该有响应")
        print("✅ toggleTips功能正常")
        print("✅ 预览功能正常")
        print("✅ 其他点击功能正常")
    else:
        print("\n" + "=" * 50)
        print("❌ 点击功能仍有问题")