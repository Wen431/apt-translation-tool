import requests

def check_server_status():
    print("检查服务器状态...")
    ports = [7777, 8888, 9999, 8999]
    
    for port in ports:
        print(f"\n检查端口 {port}:")
        try:
            response = requests.get(f"http://localhost:{port}/health", timeout=2)
            print(f"健康检查: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"状态: {data.get('status', 'N/A')}")
                print(f"消息: {data.get('message', 'N/A')}")
                
                # 测试HTML
                html_response = requests.get(f"http://localhost:{port}/", timeout=2)
                print(f"HTML: {html_response.status_code}")
                
                if html_response.status_code == 200:
                    print("[OK] 端口 {port} 服务器正常")
                    return port
                else:
                    print(f"HTML异常: {html_response.text[:100]}")
            else:
                print("健康检查失败")
        except Exception as e:
            print(f"连接失败: {e}")
    
    return None

if __name__ == "__main__":
    working_port = check_server_status()
    if working_port:
        print(f"\n工作端口: {working_port}")
        print(f"请访问: http://localhost:{working_port}/")
    else:
        print("\n没有找到工作的服务器")