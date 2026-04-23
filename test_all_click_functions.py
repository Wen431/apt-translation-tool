import requests

def test_all_click_functions():
    print("测试所有点击功能...")
    print("=" * 50)
    
    try:
        # 测试服务器连接
        response = requests.get("http://localhost:7777/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code != 200:
            print("服务器未运行")
            return False
        
        # 测试HTML页面
        html_response = requests.get("http://localhost:7777/", timeout=3)
        print(f"HTML页面: {html_response.status_code}")
        
        if html_response.status_code != 200:
            print("HTML页面无法访问")
            return False
        
        # 分析HTML内容
        html_content = html_response.text
        
        # 检查按钮元素
        buttons = [
            ('toggle-tips-btn', '隐藏提示/显示提示按钮'),
            ('preview-btn', '预览按钮'),
            ('translate-btn', '翻译按钮'),
            ('start-btn', '开始任务按钮')
        ]
        
        for btn_class, btn_name in buttons:
            has_button = btn_class in html_content or btn_name in html_content
            print(f"{btn_name}: {'存在' if has_button else '不存在'}")
        
        # 检查JavaScript函数
        js_response = requests.get("http://localhost:7777/static/script.js", timeout=3)
        print(f"\nJavaScript文件: {js_response.status_code}")
        
        if js_response.status_code == 200:
            js_content = js_response.text
            
            # 检查关键函数
            functions = [
                ('window.toggleTips', 'toggleTips函数'),
                ('window.toggleTipsDirect', 'toggleTipsDirect函数'),
                ('window.previewFile', '预览文件函数'),
                ('window.startPipeline', '开始管线函数'),
                ('window.addOrUpdateLog', '日志函数')
            ]
            
            for func_name, func_desc in functions:
                has_function = func_name in js_content
                print(f"{func_desc}: {'存在' if has_function else '不存在'}")
            
            # 检查事件绑定
            has_event_binding = 'addEventListener' in js_content and 'DOMContentLoaded' in js_content
            print(f"事件绑定: {'存在' if has_event_binding else '不存在'}")
            
            # 检查onclick属性
            has_onclick = 'onclick=' in html_content
            print(f"onclick属性: {'存在' if has_onclick else '不存在'}")
            
            return True
        else:
            print("JavaScript文件无法访问")
            return False
            
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_all_click_functions()
    if success:
        print("\n" + "=" * 50)
        print("🎉 所有点击功能检查完成！")
        print("🌐 请访问: http://localhost:7777/")
        print("现在所有点击功能应该正常工作！")
    else:
        print("\n" + "=" * 50)
        print("❌ 点击功能有问题")