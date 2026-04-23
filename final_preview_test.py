#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

def final_preview_test():
    print("最终预览功能测试...")
    print("=" * 35)
    
    # 模拟JavaScript的预览请求流程
    print("模拟JavaScript预览请求流程:")
    print("-" * 35)
    
    file_path = "correct_big_test.csv"
    
    # 1. 获取列信息 (模拟JavaScript第一步)
    print("1. 获取列信息:")
    try:
        response = requests.get("http://localhost:8899/api/columns", params={
            'file_path': file_path
        })
        
        if response.status_code == 200:
            columns_data = response.json()
            print(f"   状态: 成功")
            print(f"   文件: {columns_data['file_path']}")
            print(f"   列数: {len(columns_data['columns'])}")
            print(f"   总行数: {columns_data['total_rows']}")
            
            # 选择前3列进行预览
            selected_columns = columns_data['columns'][:3]
            print(f"   选择列: {selected_columns}")
            
            # 2. 获取预览数据 (模拟JavaScript第二步)
            print("\n2. 获取预览数据:")
            response = requests.get("http://localhost:8899/api/preview", params={
                'file_path': file_path,
                'preview_rows': 5,
                'selected_columns': ','.join(selected_columns)
            })
            
            if response.status_code == 200:
                preview_data = response.json()
                print(f"   状态: 成功")
                print(f"   预览行数: {preview_data['preview_rows']}")
                print(f"   数据行数: {len(preview_data['sample_data'])}")
                print(f"   返回列数: {len(preview_data['selected_columns'])}")
                
                # 显示样本数据
                print("\n   样本数据:")
                for i, row in enumerate(preview_data['sample_data'][:2]):
                    print(f"     行{i+1}: {row}")
                
                print("\n✅ 预览功能完全正常!")
                print("✅ 404错误已修复!")
                return True
            else:
                print(f"   ❌ 预览数据错误: {response.status_code}")
                return False
        else:
            print(f"   ❌ 列信息错误: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ 请求错误: {e}")
        return False

if __name__ == "__main__":
    success = final_preview_test()
    
    if success:
        print("\n" + "=" * 35)
        print("🎉 预览功能测试完全通过!")
        print("所有404错误已解决，用户可以正常使用预览功能")
    else:
        print("\n" + "=" * 35)
        print("❌ 预览功能仍有问题需要解决")