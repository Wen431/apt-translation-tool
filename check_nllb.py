#!/usr/bin/env python3
import requests

DEFAULT_API_URL = "http://192.168.212.134:8001"

def check_nllb():
    print(f"检查 NLLB API: {DEFAULT_API_URL}")
    try:
        res = requests.get(f"{DEFAULT_API_URL}/health", timeout=5)
        if res.status_code == 200:
            print("✅ NLLB API 连接成功!")
            print(f"响应: {res.text}")
            return True
        else:
            print(f"❌ NLLB API 响应异常: {res.status_code}")
            return False
    except Exception as e:
        print(f"❌ NLLB API 连接失败: {e}")
        return False

if __name__ == "__main__":
    check_nllb()
