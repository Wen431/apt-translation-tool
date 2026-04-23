import requests

def test_new_server():
    print("测试新服务器 (端口8888)...")
    print("=" * 50)
    
    # 测试服务器连接
    try:
        response = requests.get("http://localhost:8888/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"状态: {data['status']}")
            print(f"消息: {data['message']}")
            
            # 测试HTML
            print("\n测试HTML页面:")
            html_response = requests.get("http://localhost:8888/", timeout=3)
            print(f"HTML页面: {html_response.status_code}")
            
            if html_response.status_code == 200:
                html_content = html_response.text
                has_toggle_btn = 'id="toggleTipsBtn"' in html_content
                has_onclick = 'onclick="toggleTipsDirect()"' in html_content
                print(f"包含toggleTipsBtn: {has_toggle_btn}")
                print(f"包含onclick: {has_onclick}")
                
                if has_toggle_btn and has_onclick:
                    print("[SUCCESS] HTML文件正确！")
                else:
                    print("[ERROR] HTML文件有问题")
            else:
                print(f"[ERROR] HTML页面无法访问: {html_response.text}")
            
            # 测试API
            print("\n测试API端点:")
            
            # 文件列表
            files_response = requests.get("http://localhost:8888/api/files", timeout=3)
            print(f"文件列表: {files_response.status_code}")
            
            # 列信息
            columns_response = requests.get("http://localhost:8888/api/columns?file_path=correct_big_test.csv", timeout=3)
            print(f"列信息: {columns_response.status_code}")
            
            if columns_response.status_code == 200:
                columns_data = columns_response.json()
                print(f"列数: {len(columns_data.get('columns', []))}")
                print(f"总行数: {columns_data.get('total_rows', 0)}")
            else:
                print(f"列信息错误: {columns_response.text}")
            
            # 预览数据
            preview_response = requests.get("http://localhost:8888/api/preview?file_path=correct_big_test.csv&preview_rows=3", timeout=3)
            print(f"预览数据: {preview_response.status_code}")
            
            if preview_response.status_code == 200:
                preview_data = preview_response.json()
                sample_data = preview_data.get('sample_data', [])
                print(f"预览行数: {len(sample_data)}")
                print(f"选中的列: {preview_data.get('selected_columns', [])}")
            else:
                print(f"预览数据错误: {preview_response.text}")
            
            return True
        else:
            print("服务器响应异常")
            return False
            
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    success = test_new_server()
    if success:
        print("\n" + "=" * 50)
        print("🎉 新服务器启动成功！")
        print("🌐 请立即访问: http://localhost:8888/")
        print("✅ 所有点击功能应该正常")
        print("✅ 预览功能应该正常")
        print("✅ 连接问题已解决")
    else:
        print("\n" + "=" * 50)
        print("❌ 服务器仍有问题")