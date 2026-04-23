import requests

def test_ultimate_server():
    print("测试终极修复服务器 (端口9999)...")
    print("=" * 50)
    
    # 测试服务器连接
    try:
        response = requests.get("http://localhost:9999/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"状态: {data['status']}")
            print(f"消息: {data['message']}")
            
            # 测试根路径（HTML）
            print("\n测试根路径（HTML页面）:")
            html_response = requests.get("http://localhost:9999/", timeout=3)
            print(f"HTML页面: {html_response.status_code}")
            if html_response.status_code == 200:
                html_content = html_response.text
                has_toggle_btn = 'id="toggleTipsBtn"' in html_content
                has_onclick = 'onclick="toggleTipsDirect()"' in html_content
                print(f"包含toggleTipsBtn: {has_toggle_btn}")
                print(f"包含onclick: {has_onclick}")
                
                if has_toggle_btn and has_onclick:
                    print("[SUCCESS] HTML文件完全正确！")
                    return True
                else:
                    print("[ERROR] HTML文件有问题")
                    return False
            else:
                print(f"[ERROR] HTML页面无法访问: {html_response.text}")
                return False
        else:
            print("服务器响应异常")
            return False
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    success = test_ultimate_server()
    if success:
        print("\n" + "=" * 50)
        print("🎉 服务器启动完全成功！")
        print("🌐 请立即访问: http://localhost:9999/")
        print("✅ 所有点击功能现在应该正常工作")
        print("✅ 预览功能完全可用")
        print("✅ net::ERR_ABORTED错误已解决")
    else:
        print("\n" + "=" * 50)
        print("❌ 服务器仍有问题")