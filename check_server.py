import requests

def check_current_server():
    print("检查当前服务器状态...")
    print("端口8888:")
    try:
        response = requests.get("http://localhost:8888/health", timeout=3)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print("服务器正在运行")
            return True
        else:
            print("服务器异常")
            return False
    except Exception as e:
        print(f"服务器未运行: {e}")
        return False

if __name__ == "__main__":
    check_current_server()