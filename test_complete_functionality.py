import requests

def test_complete_functionality():
    print("测试完整功能...")
    print("=" * 40)
    
    # 1. 测试静态文件
    print("1. 静态文件测试:")
    
    try:
        response = requests.get("http://localhost:8999/", timeout=3)
        print(f"   HTML: {response.status_code}")
        if response.status_code == 200:
            html = response.text
            has_toggle_btn = 'id="toggleTipsBtn"' in html
            has_onclick = 'onclick="toggleTipsDirect()"' in html
            print(f"   包含toggleTipsBtn: {has_toggle_btn}")
            print(f"   包含onclick: {has_onclick}")
            
            if has_toggle_btn and has_onclick:
                print("   [OK] HTML文件正确")
            else:
                print("   [ERROR] HTML文件有问题")
        else:
            print("   [ERROR] HTML无法访问")
    except Exception as e:
        print(f"   [ERROR] HTML测试失败: {e}")
    
    # 2. 测试API端点
    print("\n2. API端点测试:")
    
    # 测试文件列表
    try:
        response = requests.get("http://localhost:8999/api/files", timeout=3)
        print(f"   文件列表: {response.status_code}")
        if response.status_code == 200:
            files_data = response.json()
            print(f"   找到 {len(files_data.get('items', []))} 个CSV文件")
        else:
            print("   [ERROR] 文件列表API失败")
    except Exception as e:
        print(f"   [ERROR] 文件列表测试失败: {e}")
    
    # 测试列信息
    try:
        response = requests.get("http://localhost:8999/api/columns?file_path=correct_big_test.csv", timeout=3)
        print(f"   列信息: {response.status_code}")
        if response.status_code == 200:
            columns_data = response.json()
            print(f"   列数: {len(columns_data.get('columns', []))}")
            print(f"   总行数: {columns_data.get('total_rows', 0)}")
        else:
            print("   [ERROR] 列信息API失败")
    except Exception as e:
        print(f"   [ERROR] 列信息测试失败: {e}")
    
    # 测试预览数据
    try:
        response = requests.get("http://localhost:8999/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=3)
        print(f"   预览数据: {response.status_code}")
        if response.status_code == 200:
            preview_data = response.json()
            sample_data = preview_data.get('sample_data', [])
            print(f"   预览行数: {len(sample_data)}")
            print(f"   选中的列: {preview_data.get('selected_columns', [])}")
        else:
            print("   [ERROR] 预览数据API失败")
    except Exception as e:
        print(f"   [ERROR] 预览数据测试失败: {e}")
    
    print("\n" + "=" * 40)
    print("所有测试完成！")
    print("请访问 http://localhost:8999/ 测试完整功能")

if __name__ == "__main__":
    test_complete_functionality()