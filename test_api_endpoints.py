import requests

def test_api_endpoints():
    print("测试API端点...")
    print("=" * 50)
    
    # 测试8888端口服务器
    print("测试端口8888:")
    
    try:
        # 健康检查
        health_response = requests.get("http://localhost:8888/health", timeout=3)
        print(f"健康检查: {health_response.status_code}")
        
        if health_response.status_code != 200:
            print("服务器未运行")
            return
        
        # 测试现有API
        print("\n现有API测试:")
        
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
        
        # 测试缺失的API/run
        print("\n缺失API测试:")
        run_response = requests.get("http://localhost:8888/api/run", timeout=3)
        print(f"API/run: {run_response.status_code}")
        
        if run_response.status_code == 404:
            print("[WARNING] API/run 端点缺失")
        else:
            print(f"API/run: {run_response.text}")
            
    except Exception as e:
        print(f"测试失败: {e}")

if __name__ == "__main__":
    test_api_endpoints()