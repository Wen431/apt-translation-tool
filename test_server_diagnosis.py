#!/usr/bin/env python3
"""
服务器诊断测试脚本
"""
import requests
import sys
import json

BASE_URL = "http://localhost:3000"

def test_api(endpoint, method="GET", data=None):
    """测试API端点"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n测试: {method} {url}")
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        else:
            response = requests.post(url, json=data, timeout=5)
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:500]}")
        
        if response.status_code == 200:
            try:
                return response.json()
            except:
                return {"raw": response.text}
        else:
            return {"error": f"HTTP {response.status_code}", "detail": response.text}
            
    except requests.exceptions.ConnectionError as e:
        print(f"❌ 连接错误: 服务器未启动或无法访问")
        print(f"   详细信息: {e}")
        return {"error": "connection_failed"}
    except Exception as e:
        print(f"❌ 错误: {e}")
        return {"error": str(e)}

def main():
    print("="*70)
    print("  CSV Pipeline 服务器诊断工具")
    print("="*70)
    
    # 测试1: 健康检查
    print("\n【测试1】健康检查")
    result = test_api("/health")
    
    # 测试2: 获取文件列表
    print("\n【测试2】获取文件列表")
    files_result = test_api("/api/files")
    
    if files_result and "items" in files_result:
        print(f"✅ 找到 {len(files_result['items'])} 个文件")
        if files_result['items']:
            print(f"   第一个文件: {files_result['items'][0]['name']}")
    
    # 测试3: 获取状态
    print("\n【测试3】获取处理状态")
    status = test_api("/api/status")
    
    if status and "running" in status:
        print(f"   运行状态: {'处理中' if status['running'] else '空闲'}")
        print(f"   进度: {status.get('progress', 0)}%")
    
    # 测试4: 如果有文件，测试列信息API
    if files_result and "items" in files_result and files_result['items']:
        first_file = files_result['items'][0]
        print(f"\n【测试4】获取列信息 ({first_file['name']})")
        columns = test_api(f"/api/columns?file_path={first_file['path']}")
        
        if columns and "columns" in columns:
            print(f"✅ 找到 {len(columns['columns'])} 个字段")
    
    print("\n" + "="*70)
    print("  诊断完成")
    print("="*70)
    
    # 检查是否有错误
    if files_result and files_result.get("error") == "connection_failed":
        print("\n❌ 无法连接到服务器！")
        print("   请确保 complete_web_server.py 正在运行")
        print("   运行命令: python complete_web_server.py")
        sys.exit(1)
    else:
        print("\n✅ 服务器诊断通过！")
        print("   请在浏览器中打开 complete_pipeline.html")

if __name__ == "__main__":
    main()
