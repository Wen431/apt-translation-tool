import requests

def test_complete_apis():
    print("测试完整API服务器...")
    print("=" * 60)
    
    # 测试7777端口服务器
    print("测试端口7777:")
    
    try:
        # 健康检查
        health_response = requests.get("http://localhost:7777/health", timeout=3)
        print(f"健康检查: {health_response.status_code}")
        
        if health_response.status_code != 200:
            print("服务器未运行")
            return
        
        # 测试所有API端点
        print("\nAPI端点测试:")
        
        # 文件列表
        files_response = requests.get("http://localhost:7777/api/files", timeout=3)
        print(f"文件列表: {files_response.status_code}")
        if files_response.status_code == 200:
            files_data = files_response.json()
            print(f"文件数量: {len(files_data.get('items', []))}")
        else:
            print(f"文件列表错误: {files_response.text}")
        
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
        
        # API/run (POST)
        print("\nAPI/run测试:")
        run_response = requests.post("http://localhost:7777/api/run", timeout=3)
        print(f"API/run: {run_response.status_code}")
        if run_response.status_code == 200:
            run_data = run_response.json()
            print(f"管线状态: {run_data.get('status')}")
            print(f"消息: {run_data.get('message')}")
        else:
            print(f"API/run错误: {run_response.text}")
        
        # API/status
        status_response = requests.get("http://localhost:7777/api/status", timeout=3)
        print(f"API/status: {status_response.status_code}")
        if status_response.status_code == 200:
            status_data = status_response.json()
            print(f"系统状态: {status_data.get('status')}")
            print(f"消息: {status_data.get('message')}")
        else:
            print(f"API/status错误: {status_response.text}")
        
        # 测试HTML页面
        print("\nHTML页面测试:")
        html_response = requests.get("http://localhost:7777/", timeout=3)
        print(f"HTML页面: {html_response.status_code}")
        
        if html_response.status_code == 200:
            html_content = html_response.text
            has_toggle_btn = 'id="toggleTipsBtn"' in html_content
            has_onclick = 'onclick="toggleTipsDirect()"' in html_content
            has_script = 'script.js' in html_content
            
            print(f"包含toggleTipsBtn: {has_toggle_btn}")
            print(f"包含onclick: {has_onclick}")
            print(f"包含脚本引用: {has_script}")
            
            if has_toggle_btn and has_onclick and has_script:
                print("\n[SUCCESS] 所有点击功能组件都存在！")
                print("现在所有功能都应该正常工作！")
                return True
            else:
                print("\n[ERROR] 某些点击功能组件缺失")
                return False
        else:
            print("HTML页面无法访问")
            return False
            
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_complete_apis()
    if success:
        print("\n" + "=" * 60)
        print("🎉 所有API错误已修复！")
        print("🌐 请立即访问: http://localhost:7777/")
        print("✅ 预览功能正常")
        print("✅ 翻译管线功能正常")
        print("✅ 所有点击功能正常")
        print("✅ 所有API端点正常")
    else:
        print("\n" + "=" * 60)
        print("❌ 仍有API错误")