import requests

def quick_test():
    print("快速测试新服务器...")
    
    try:
        response = requests.get("http://localhost:8888/health", timeout=3)
        print(f"健康检查: {response.status_code}")
        
        if response.status_code == 200:
            print("服务器正常运行")
            
            # 测试HTML
            html_response = requests.get("http://localhost:8888/", timeout=3)
            print(f"HTML页面: {html_response.status_code}")
            
            if html_response.status_code == 200:
                print("HTML页面正常")
                return True
            else:
                print("HTML页面有问题")
                return False
        else:
            print("服务器异常")
            return False
            
    except Exception as e:
        print(f"连接失败: {e}")
        return False

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n服务器正常工作！")
        print("请访问: http://localhost:8888/")
    else:
        print("\n服务器有问题")