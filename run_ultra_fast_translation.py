#!/usr/bin/env python3
"""
超高速翻译启动脚本
简化使用方式，自动配置最优参数
"""
import sys
import os
import glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from translate_csv_ultra_fast import main

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="超高速CSV翻译工具")
    parser.add_argument("files", nargs="*", help="CSV文件路径")
    parser.add_argument("--api", default=None, help="NLLB API地址")
    parser.add_argument("--batch", type=int, default=256, help="批次大小")
    parser.add_argument("--workers", type=int, default=8, help="并发线程数")
    
    args = parser.parse_args()
    
    if not args.files:
        csv_files = glob.glob("*.csv")
        csv_files = [f for f in csv_files if "_翻译_" not in f]
        
        if not csv_files:
            print("未找到需要翻译的CSV文件")
            sys.exit(1)
        
        args.files = csv_files
    
    sys.argv = ["translate_csv_ultra_fast.py"] + args.files + [
        "--api", args.api or "http://192.168.212.134:8001",
        "--batch", str(args.batch),
        "--workers", str(args.workers)
    ]
    
    main()
