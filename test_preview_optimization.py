#!/usr/bin/env python3
"""
测试预览优化功能
"""
import requests
import json

def test_preview_optimization():
    base_url = "http://localhost:8002"
    
    # 测试1: 获取文件列表
    print("=== 测试1: 获取文件列表 ===")
    try:
        response = requests.get(f"{base_url}/api/files")
        if response.status_code == 200:
            files_data = response.json()
            print(f"✅ 获取文件列表成功: {len(files_data.get('items', []))} 个文件")
            
            # 找到第一个CSV文件进行测试
            csv_files = [item for item in files_data.get('items', []) if item.get('name', '').lower().endswith('.csv')]
            if csv_files:
                test_file = csv_files[0]
                file_path = test_file.get('path', '')
                print(f"📁 测试文件: {test_file.get('name', '')}")
                print(f"📁 文件路径: {file_path}")
                
                # 测试2: 获取列信息
                print("\n=== 测试2: 获取列信息 ===")
                response = requests.get(f"{base_url}/api/columns?file_path={file_path}")
                if response.status_code == 200:
                    columns_data = response.json()
                    print(f"✅ 获取列信息成功: {len(columns_data.get('columns', []))} 个字段")
                    print(f"📊 字段列表: {columns_data.get('columns', [])}")
                    
                    # 测试3: 获取优化预览数据（只加载前10行）
                    print("\n=== 测试3: 获取优化预览数据 ===")
                    # 使用真实存在的字段
                    selected_fields = "sender,subject,tag"
                    response = requests.get(f"{base_url}/api/preview?file_path={file_path}&rows=10&selected_columns={selected_fields}")
                    if response.status_code == 200:
                        preview_data = response.json()
                        columns = preview_data.get('all_columns', []) or preview_data.get('columns', [])
                        rows = preview_data.get('sample_data', []) or preview_data.get('rows', [])
                        selected_list = preview_data.get('selected_columns', [])
                        print(f"✅ 获取优化预览数据成功: {len(columns)} 个字段, {len(rows)} 行")
                        print(f"📋 选中的字段: {selected_list}")
                        print(f"📋 前3行数据预览:")
                        for i, row in enumerate(rows[:3]):
                            print(f"  第{i+1}行: {row}")
                    else:
                        print(f"❌ 获取优化预览数据失败: {response.status_code}")
                        print(f"📋 错误信息: {response.text}")
                    
                    # 测试4: 获取完整数据（全量数据+所有字段）
                    print("\n=== 测试4: 获取完整数据 ===")
                    response = requests.get(f"{base_url}/api/preview?file_path={file_path}&rows=0&selected_columns=")
                    if response.status_code == 200:
                        full_data = response.json()
                        columns = full_data.get('all_columns', []) or full_data.get('columns', [])
                        rows = full_data.get('sample_data', []) or full_data.get('rows', [])
                        print(f"✅ 获取完整数据成功: {len(columns)} 个字段, {len(rows)} 行")
                        print(f"📊 完整数据统计:")
                        print(f"  总字段数: {len(columns)}")
                        print(f"  总行数: {len(rows)}")
                    else:
                        print(f"❌ 获取完整数据失败: {response.status_code}")
                        print(f"📋 错误信息: {response.text}")
                else:
                    print(f"❌ 获取列信息失败: {response.status_code}")
                    print(f"📋 错误信息: {response.text}")
            else:
                print("❌ 没有找到CSV文件用于测试")
        else:
            print(f"❌ 获取文件列表失败: {response.status_code}")
            print(f"📋 错误信息: {response.text}")
    except Exception as e:
        print(f"❌ 测试过程中出现异常: {e}")

if __name__ == "__main__":
    test_preview_optimization()