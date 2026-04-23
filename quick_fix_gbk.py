#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速修复GBK编码问题
"""

import os

def quick_fix_gbk_files():
    """快速修复GBK编码文件"""
    csv_files = []
    
    # 扫描所有CSV文件
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    
    print(f"找到 {len(csv_files)} 个CSV文件")
    
    success_count = 0
    
    for csv_file in csv_files:
        try:
            print(f"处理: {csv_file}")
            
            # 尝试用GBK读取
            with open(csv_file, 'r', encoding='gbk', errors='replace') as f:
                content = f.read()
            
            # 写入UTF-8编码
            with open(csv_file, 'w', encoding='utf-8-sig') as f:
                f.write(content)
            
            success_count += 1
            print(f"✅ 已修复")
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
    
    print(f"\n🎉 完成! 成功修复 {success_count}/{len(csv_files)} 个文件")

if __name__ == "__main__":
    quick_fix_gbk_files()