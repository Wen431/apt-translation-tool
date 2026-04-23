import requests

def simple_check():
    print("简单状态检查...")
    print("=" * 30)
    
    # 检查HTML
    try:
        response = requests.get("http://localhost:8899/", timeout=3)
        print(f"HTML状态: {response.status_code}")
        if response.status_code == 200:
            html = response.text
            print("HTML内容检查:")
            print(f"  包含toggleTipsBtn: {'id=\"toggleTipsBtn\"' in html}")
            print(f"  包含onclick: {'onclick=\"toggleTipsDirect()\"' in html}")
            print(f"  包含toggleTips: {'toggleTips' in html}")
        else:
            print("HTML无法访问")
    except Exception as e:
        print(f"HTML检查失败: {e}")
    
    # 检查JS
    try:
        response = requests.get("http://localhost:8899/static/script.js", timeout=3)
        print(f"\\nJS状态: {response.status_code}")
        if response.status_code == 200:
            js = response.text
            print("JS内容检查:")
            print(f"  包含toggleTips函数: {'window.toggleTips' in js}")
            print(f"  包含DOMContentLoaded: {'DOMContentLoaded' in js}")
            print(f"  包含toggleTipsDirect: {'toggleTipsDirect' in js}")
        else:
            print("JS无法访问")
    except Exception as e:
        print(f"JS检查失败: {e}")

if __name__ == "__main__":
    simple_check()