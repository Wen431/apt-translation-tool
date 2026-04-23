#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import urllib.parse

def simulate_js_request():
    print("模拟JavaScript预览请求...")
    print("=" * 40)
    
    file_path = "correct_big_test.csv"
    rowLimit = 10
    selectedColumns = ["sender", "rcpt", "subject"]  # 模拟选择的列
    
    # 构建完全相同的URL
    base_url = "http://localhost:8899/api/preview"
    params = {
        'file_path': file_path,
        'preview_rows': rowLimit,
        'selected_columns': ','.join(selectedColumns)
    }
    
    # 编码URL参数
    encoded_params = urllib.parse.urlencode(params)
    full_url = f"{base_url}?{encoded_params}"
    
    print(f"请求URL: {full_url}")
    print(f"参数: {params}")
    print("-" * 40)
    
    try:
        # 发送请求
        response = requests.get(full_url, timeout=10)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print("响应成功!")
            print(f"文件路径: {data.get('file_path')}")
            print(f"总行数: {data.get('total_rows')}")
            print(f"预览行数: {data.get('preview_rows')}")
            print(f"列数: {len(data.get('selected_columns', []))}")
            print(f"数据行数: {len(data.get('sample_data', []))}")
            return True
        else:
            print(f"响应失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
            
    except Exception as e:
        print(f"请求异常: {e}")
        return False

def test_different_scenarios():
    print("\n测试不同场景...")
    print("=" * 40)
    
    scenarios = [
        {
            "name": "正常请求",
            "params": {
                'file_path': 'correct_big_test.csv',
                'preview_rows': 5,
                'selected_columns': 'sender,rcpt,subject'
            }
        },
        {
            "name": "空文件路径",
            "params": {
                'file_path': '',
                'preview_rows': 5
            }
        },
        {
            "name": "不存在文件",
            "params": {
                'file_path': 'nonexistent.csv',
                'preview_rows': 5
            }
        },
        {
            "name": "无参数",
            "params": {}
        }
    ]
    
    for scenario in scenarios:
        print(f"\n场景: {scenario['name']}")
        print("-" * 20)
        
        try:
            response = requests.get("http://localhost:8899/api/preview", params=scenario['params'], timeout=5)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 404:
                print(f"404错误: {response.text}")
            elif response.status_code != 200:
                print(f"其他错误: {response.text}")
            else:
                print("成功")
                
        except Exception as e:
            print(f"异常: {e}")

if __name__ == "__main__":
    success = simulate_js_request()
    test_different_scenarios()
    
    if success:
        print("\n✅ JavaScript请求可以正常工作")
    else:
        print("\n❌ JavaScript请求有问题")