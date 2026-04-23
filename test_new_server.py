import requests

def test_new_server():
    print("测试新服务器 (端口8999)...")
    print("=" * 40)
    
    # 测试服务器连接
    try:
        response = requests.get("http://localhost:8999/health", timeout=3)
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
    success = test_new_server()
    if success:
        print("\n新服务器启动成功！")
        print("请访问: http://localhost:8999/")
        print("这个服务器应该包含:")
        print("- 修复后的HTML和JavaScript文件")
        print("- 完整的API端点 (/api/files, /api/columns, /api/preview)")
        print("- 解决了net::ERR_ABORTED问题")
    else:
        print("\n服务器启动失败")