import requests
import time

def check_all_servers():
    print("检查所有服务器端口...")
    print("=" * 50)
    
    ports = [9999, 7777, 8999, 8899]
    
    for port in ports:
        print(f"\n检查端口 {port}:")
        try:
            # 测试健康检查
            response = requests.get(f"http://localhost:{port}/health", timeout=2)
            print(f"  健康检查: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  状态: {data.get('status', 'N/A')}")
                print(f"  消息: {data.get('message', 'N/A')}")
                
                # 测试根路径
                html_response = requests.get(f"http://localhost:{port}/", timeout=2)
                print(f"  HTML页面: {html_response.status_code}")
                
                if html_response.status_code == 200:
                    print(f"  [OK] 端口 {port} 服务器正常运行")
                    
                    # 测试API
                    try:
                        api_response = requests.get(f"http://localhost:{port}/api/columns?file_path=correct_big_test.csv", timeout=5)
                        print(f"  列API: {api_response.status_code}")
                        if api_response.status_code == 200:
                            print(f"  [SUCCESS] 端口 {port} 的API完全正常！")
                            return port
                    except Exception as e:
                        print(f"  API错误: {e}")
                else:
                    print(f"  HTML页面有问题")
            else:
                print(f"  健康检查失败")
                
        except requests.exceptions.Timeout:
            print(f"  [TIMEOUT] 端口 {port} 无响应")
        except requests.exceptions.ConnectionError:
            print(f"  [连接错误] 端口 {port} 无法连接")
        except Exception as e:
            print(f"  [错误] {e}")
    
    print(f"\n" + "=" * 50)
    print("没有找到正常运行的服务器")
    return None

if __name__ == "__main__":
    working_port = check_all_servers()
    if working_port:
        print(f"\n🎯 请使用这个地址: http://localhost:{working_port}/")
    else:
        print(f"\n❌ 需要启动服务器")