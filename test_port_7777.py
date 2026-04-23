import requests

def test_port_7777():
    print("测试端口7777...")
    try:
        response = requests.get("http://localhost:7777/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"状态: {data['status']}")
            print(f"消息: {data['message']}")
            return True
        else:
            print("服务器响应异常")
            return False
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    if test_port_7777():
        print("7777端口服务器正在运行")
    else:
        print("7777端口服务器未运行，需要启动")