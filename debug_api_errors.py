import requests

def debug_api_errors():
    print("调试API 500错误...")
    print("=" * 50)
    
    # 测试各个API端点
    test_cases = [
        ("文件列表", "GET", "http://localhost:9999/api/files"),
        ("列信息", "GET", "http://localhost:9999/api/columns?file_path=correct_big_test.csv"),
        ("预览数据", "GET", "http://localhost:9999/api/preview?file_path=correct_big_test.csv&preview_rows=5")
    ]
    
    for name, method, url in test_cases:
        print(f"\n测试: {name}")
        print(f"URL: {url}")
        print(f"方法: {method}")
        
        try:
            response = requests.get(url, timeout=10)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"响应成功: {type(data)}")
                if isinstance(data, dict):
                    for key, value in data.items():
                        if isinstance(value, list):
                            print(f"  {key}: {len(value)} 项")
                        elif isinstance(value, (int, float)):
                            print(f"  {key}: {value}")
                        else:
                            print(f"  {key}: {str(value)[:50]}...")
            else:
                print(f"错误响应: {response.text[:200]}")
                
        except requests.exceptions.ConnectionError as e:
            print(f"连接错误: {e}")
        except requests.exceptions.Timeout as e:
            print(f"超时错误: {e}")
        except Exception as e:
            print(f"其他错误: {e}")
    
    # 检查文件是否存在
    print(f"\n检查文件:")
    files_to_check = ["correct_big_test.csv", "test.csv"]
    for file in files_to_check:
        exists = os.path.exists(file)
        size = os.path.getsize(file) if exists else 0
        print(f"  {file}: {'存在' if exists else '不存在'} ({size} bytes)")

if __name__ == "__main__":
    import os
    debug_api_errors()