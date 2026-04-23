#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复单个文件的编码问题
"""

import sys

def fix_file(file_path):
    """修复单个文件编码"""
    try:
        print(f"处理文件: {file_path}")
        
        # 尝试用GBK读取
        with open(file_path, 'r', encoding='gbk', errors='replace') as f:
            content = f.read()
        
        # 写入UTF-8编码
        with open(file_path, 'w', encoding='utf-8-sig') as f:
            f.write(content)
        
        print(f"✅ 已修复")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("使用方法: python fix_one_file.py <文件路径>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    if fix_file(file_path):
        print("修复成功")
    else:
        print("修复失败")
        sys.exit(1)