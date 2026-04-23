#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def test_preview_api():
    print("测试预览API...")
    print("=" * 40)
    
    # 首先获取文件列表
    print("1. 获取文件列表:")
    try:
        response = requests.get("http://localhost:8899/api/files")
        if response.status_code == 200:
            files_data = response.json()
            print(f"   文件总数: {files_data['total_count']}")
            
            if files_data['items']:
                # 选择第一个文件进行预览测试
                first_file = files_data['items'][0]
                file_path = first_file['path']
                print(f"   测试文件: {first_file['name']}")
                
                # 测试预览API
                print("\n2. 测试预览API:")
                preview_params = {
                    'file_path': file_path,
                    'preview_rows': 5,
                    'selected_columns': ''
                }
                
                try:
                    response = requests.get("http://localhost:8899/api/preview", params=preview_params)
                    if response.status_code == 200:
                        preview_data = response.json()
                        print(f"   预览成功:")
                        print(f"   - 文件路径: {preview_data['file_path']}")
                        print(f"   - 总行数: {preview_data['total_rows']}")
                        print(f"   - 预览行数: {preview_data['preview_rows']}")
                        print(f"   - 列数: {len(preview_data['selected_columns'])}")
                        print(f"   - 数据行数: {len(preview_data['sample_data'])}")
                        print("   ✅ 预览API正常")
                    else:
                        print(f"   ❌ 预览API错误: {response.status_code}")
                        print(f"   错误信息: {response.text}")
                except Exception as e:
                    print(f"   ❌ 预览API错误: {e}")
            else:
                print("   ⚠️ 没有找到CSV文件")
        else:
            print(f"   ❌ 文件列表错误: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 文件列表错误: {e}")

if __name__ == "__main__":
    test_preview_api()