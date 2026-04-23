#!/usr/bin/env python3
"""
字典翻译性能测试脚本
测试 super_fast_dict_service.py 是否达到 4000-5000 行/s
"""

import time
import os
import sys
sys.path.append('.')

from translate_csv import process_csv
from nllb_translator import NLLBTranslator

def test_translation_speed():
    # 检查测试文件
    test_file = 'test_large.csv'
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在: {test_file}")
        return
    
    # 加载测试文件计算行数
    with open(test_file, 'r', encoding='utf-8') as f:
        line_count = sum(1 for line in f) - 1  # 减去标题行
    
    print(f"📊 测试文件: {test_file}")
    print(f"📈 总行数: {line_count}")
    
    # 初始化字典翻译器
    print("🔧 初始化字典翻译器...")
    api_url = "http://localhost:8001"  # 字典服务地址
    translator = NLLBTranslator(api_url=api_url)
    
    # 检查服务连接
    print("🔍 检查服务连接...", end="", flush=True)
    if translator.check_health():
        print(" ✅ 成功连接!")
    else:
        print(" ❌ 无法连接!")
        print(f"   请确保字典翻译服务正在运行: {api_url}")
        return
    
    # 开始性能测试
    print("⚡ 开始性能测试...")
    result_file = 'test_dict_performance_result.csv'
    
    try:
        start_time = time.time()
        
        # 执行翻译
        result = process_csv(test_file, translator, batch_size=1000)
        
        end_time = time.time()
        
        # 计算性能指标
        duration = end_time - start_time
        rows_per_second = line_count / duration
        
        print("\n🎯 性能测试结果:")
        print(f"   📊 总行数: {line_count}")
        print(f"   ⏱️  用时: {duration:.2f} 秒")
        print(f"   🚀 速度: {rows_per_second:.2f} 行/秒")
        print(f"   📝 结果文件: {result}")
        
        # 检查是否达到目标
        if rows_per_second >= 4000:
            print("\n🎉 ✅ 目标达成!")
            print(f"   🏆 成功达到 {rows_per_second:.0f} 行/秒")
            print("   🎯 超过 4000 行/s 的目标!")
        else:
            print("\n⚠️  目标未完全达成")
            print(f"   📊 当前速度: {rows_per_second:.0f} 行/秒")
            print(f"   🎯 需要: 4000+ 行/秒")
            improvement_needed = 4000 / rows_per_second
            print(f"   💡 需要 {improvement_needed:.1f}x 的优化")
        
        # 验证翻译质量
        if os.path.exists(result_file):
            print("\n🔍 验证翻译质量...")
            with open(result_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if lines:
                # 检查前几行翻译结果
                for i, line in enumerate(lines[:5]):
                    if i == 0:  # 跳过标题行
                        print(f"   📋 标题行: {line.strip()}")
                        continue
                    
                    parts = line.strip().split('----<翻译>---')
                    if len(parts) == 2:
                        original, translated = parts
                        print(f"   📝 第{i}行翻译成功")
                        print(f"      原文: {original[:50]}...")
                        print(f"      译文: {translated[:50]}...")
                    else:
                        print(f"   ⚠️  第{i}行翻译格式异常")
        
    except Exception as e:
        print(f"\n❌ 翻译失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_translation_speed()