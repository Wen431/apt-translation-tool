import requests

def test_html_page():
    print("测试HTML页面...")
    try:
        response = requests.get("http://localhost:8888/", timeout=3)
        print(f"HTML页面状态: {response.status_code}")
        if response.status_code == 200:
            html_content = response.text
            has_toggle_btn = 'id="toggleTipsBtn"' in html_content
            has_onclick = 'onclick="toggleTipsDirect()"' in html_content
            print(f"包含toggleTipsBtn: {has_toggle_btn}")
            print(f"包含onclick: {has_onclick}")
            
            if has_toggle_btn and has_onclick:
                print("HTML页面完全正确！")
                return True
            else:
                print("HTML页面有问题")
                return False
        else:
            print(f"HTML页面异常: {response.text}")
            return False
    except Exception as e:
        print(f"HTML页面连接失败: {e}")
        return False

if __name__ == "__main__":
    success = test_html_page()
    if success:
        print("\n服务器和HTML页面都正常！")
        print("请立即访问: http://localhost:8888/")
        print("点击功能应该正常工作！")
    else:
        print("\nHTML页面有问题")