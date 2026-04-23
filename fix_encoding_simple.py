#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编码修复工具 - 无需额外依赖
"""

import os
import codecs
from pathlib import Path

def fix_file_encoding_simple(file_path):
    """简单修复文件编码，尝试常见编码"""
    try:
        print(f"处理文件: {file_path}")
        
        # 尝试多种编码
        encodings_to_try = ['utf-8-sig', 'gbk', 'gb2312', 'utf-8', 'latin-1']
        content = None
        
        for encoding in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"✅ 成功使用编码: {encoding}")
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            print(f"❌ 无法读取文件: {file_path}")
            return False
        
        # 写入UTF-8编码
        with open(file_path, 'w', encoding='utf-8-sig') as f:
            f.write(content)
        
        print(f"✅ 已转换为UTF-8编码")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败 {file_path}: {e}")
        return False

def fix_all_csv_files():
    """修复所有CSV文件的编码"""
    csv_files = []
    
    # 扫描所有CSV文件
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    
    print(f"找到 {len(csv_files)} 个CSV文件")
    
    # 修复每个文件
    success_count = 0
    for csv_file in csv_files:
        print(f"\n{'='*50}")
        if fix_file_encoding_simple(csv_file):
            success_count += 1
    
    print(f"\n{'='*50}")
    print(f"🎉 完成! 成功修复 {success_count}/{len(csv_files)} 个文件")

if __name__ == "__main__":
    fix_all_csv_files()