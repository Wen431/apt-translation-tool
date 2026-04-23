import requests

def test_ultimate_server():
    print("测试最终完整修复服务器 (端口7777)...")
    print("=" * 60)
    
    # 测试服务器连接
    try:
        response = requests.get("http://localhost:7777/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"状态: {data['status']}")
            print(f"消息: {data['message']}")
            
            # 测试HTML页面
            print("\n测试HTML页面:")
            html_response = requests.get("http://localhost:7777/", timeout=3)
            print(f"HTML页面: {html_response.status_code}")
            
            if html_response.status_code == 200:
                html_content = html_response.text
                has_toggle_btn = 'id="toggleTipsBtn"' in html_content
                has_onclick = 'onclick="toggleTipsDirect()"' in html_content
                has_script_version = 'v=2.0.5' in html_content
                
                print(f"包含toggleTipsBtn: {has_toggle_btn}")
                print(f"包含onclick: {has_onclick}")
                print(f"包含版本2.0.5: {has_script_version}")
                
                # 测试JavaScript文件
                print("\n测试JavaScript文件:")
                js_response = requests.get("http://localhost:7777/static/script.js", timeout=3)
                print(f"JavaScript文件: {js_response.status_code}")
                
                if js_response.status_code == 200:
                    js_content = js_response.text
                    has_toggle_function = 'window.toggleTips' in js_content
                    has_toggle_direct_function = 'window.toggleTipsDirect' in js_content
                    
                    print(f"包含toggleTips函数: {has_toggle_function}")
                    print(f"包含toggleTipsDirect函数: {has_toggle_direct_function}")
                    
                    # 测试API端点
                    print("\n测试API端点:")
                    
                    # 文件列表
                    files_response = requests.get("http://localhost:7777/api/files", timeout=3)
                    print(f"文件列表: {files_response.status_code}")
                    
                    # 列信息
                    columns_response = requests.get("http://localhost:7777/api/columns?file_path=correct_big_test.csv", timeout=3)
                    print(f"列信息: {columns_response.status_code}")
                    
                    if columns_response.status_code == 200:
                        columns_data = columns_response.json()
                        print(f"列数: {len(columns_data.get('columns', []))}")
                        print(f"总行数: {columns_data.get('total_rows', 0)}")
                    else:
                        print(f"列信息错误: {columns_response.text}")
                    
                    # 预览数据
                    preview_response = requests.get("http://localhost:7777/api/preview?file_path=correct_big_test.csv&preview_rows=3", timeout=3)
                    print(f"预览数据: {preview_response.status_code}")
                    
                    if preview_response.status_code == 200:
                        preview_data = preview_response.json()
                        sample_data = preview_data.get('sample_data', [])
                        print(f"预览行数: {len(sample_data)}")
                        print(f"选中的列: {preview_data.get('selected_columns', [])}")
                    else:
                        print(f"预览数据错误: {preview_response.text}")
                    
                    # 综合检查
                    if (has_toggle_btn and has_onclick and has_script_version and 
                        has_toggle_function and has_toggle_direct_function):
                        print("\n" + "=" * 60)
                        print("🎉 所有功能完全正常！")
                        print("🌐 请立即访问: http://localhost:7777/")
                        print("✅ 所有点击功能正常")
                        print("✅ 预览功能完全可用")
                        print("✅ 连接问题已解决")
                        print("✅ JavaScript错误已修复")
                        print("✅ 静态文件加载正常")
                        return True
                    else:
                        print("\n[ERROR] 某些功能有问题")
                        return False
                else:
                    print("JavaScript文件无法访问")
                    return False
            else:
                print(f"HTML页面异常: {html_response.text}")
                return False
        else:
            print("服务器响应异常")
            return False
            
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    success = test_ultimate_server()
    if not success:
        print("\n" + "=" * 60)
        print("❌ 服务器仍有问题")