import requests
import time

def diagnose_server():
    print("服务器诊断...")
    print("=" * 50)
    
    # 测试不同的URL
    urls = [
        "http://localhost:8999/",
        "http://127.0.0.1:8999/",
        "http://localhost:8999/health",
        "http://127.0.0.1:8999/health"
    ]
    
    for url in urls:
        print(f"\n测试: {url}")
        try:
            start_time = time.time()
            response = requests.get(url, timeout=5)
            end_time = time.time()
            
            print(f"   状态码: {response.status_code}")
            print(f"   响应时间: {end_time - start_time:.2f}秒")
            
            if response.status_code == 200:
                print(f"   响应长度: {len(response.text)} 字符")
                if url.endswith('/') or url.endswith('/health'):
                    print(f"   响应预览: {response.text[:100]}...")
            else:
                print(f"   响应错误: {response.text[:200]}")
                
        except requests.exceptions.ConnectionError as e:
            print(f"   [ERROR] 连接错误: {e}")
        except requests.exceptions.Timeout as e:
            print(f"   [ERROR] 超时错误: {e}")
        except Exception as e:
            print(f"   [ERROR] 其他错误: {e}")
    
    print("\n" + "=" * 50)
    print("诊断完成")

if __name__ == "__main__":
    diagnose_server()