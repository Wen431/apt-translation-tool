#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编码修复工具 - 解决GBK编码问题
"""

import os
import chardet
import codecs
from pathlib import Path

def detect_encoding(file_path):
    """检测文件编码"""
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # 读取前10KB用于检测编码
            result = chardet.detect(raw_data)
            return result['encoding']
    except Exception as e:
        print(f"检测编码失败 {file_path}: {e}")
        return None

def fix_file_encoding(file_path, target_encoding='utf-8-sig'):
    """修复文件编码"""
    try:
        # 检测原始编码
        original_encoding = detect_encoding(file_path)
        print(f"文件: {file_path}")
        print(f"原始编码: {original_encoding}")
        
        if not original_encoding:
            print("无法检测编码，跳过...")
            return False
        
        # 读取文件
        with open(file_path, 'r', encoding=original_encoding, errors='replace') as f:
            content = f.read()
        
        # 写入UTF-8编码
        with open(file_path, 'w', encoding=target_encoding) as f:
            f.write(content)
        
        print(f"✅ 已修复编码: {original_encoding} -> {target_encoding}")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败 {file_path}: {e}")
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
        print(f"\n处理: {csv_file}")
        if fix_file_encoding(csv_file):
            success_count += 1
    
    print(f"\n🎉 完成! 成功修复 {success_count}/{len(csv_files)} 个文件")

if __name__ == "__main__":
    fix_all_csv_files()