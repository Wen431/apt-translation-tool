#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

def test_real_preview():
    print("测试真实CSV文件预览...")
    print("=" * 30)
    
    # 使用一个存在的CSV文件
    csv_file = "correct_big_test.csv"
    
    print(f"测试文件: {csv_file}")
    
    try:
        # 测试预览API
        response = requests.get("http://localhost:8899/api/preview", params={
            'file_path': csv_file,
            'preview_rows': 3
        })
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("预览成功!")
            print(f"文件路径: {data['file_path']}")
            print(f"总行数: {data['total_rows']}")
            print(f"预览行数: {data['preview_rows']}")
            print(f"列数: {len(data['selected_columns'])}")
            print(f"列名: {data['selected_columns']}")
            print(f"数据行数: {len(data['sample_data'])}")
            
            if data['sample_data']:
                print("样本数据:")
                for i, row in enumerate(data['sample_data'][:2]):
                    print(f"  行{i+1}: {row}")
        else:
            print(f"预览失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"测试错误: {e}")

if __name__ == "__main__":
    test_real_preview()