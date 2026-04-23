#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from optimized_translation import OptimizedTranslator

def test_translation():
    translator = OptimizedTranslator()
    
    # 测试案例
    test_cases = [
        "Hello World",
        "This is a test", 
        "Computer Science",
        "Performance Optimization",
        "Machine Learning and AI",
        "Welcome to our service",
        "Thank you for using",
        "Quick brown fox",
        "The quick brown fox jumps over the lazy dog",
        "Artificial intelligence and machine learning are transforming the world"
    ]
    
    print("测试优化翻译算法:")
    print("=" * 50)
    
    for i, text in enumerate(test_cases, 1):
        translated = translator.translate_single(text)
        is_chinese = all('\u4e00' <= c <= '\u9fff' for c in translated.replace(' ', ''))
        
        print(f"{i}. 原文: {text}")
        print(f"   译文: {translated}")
        print(f"   纯中文: {'是' if is_chinese else '否'}")
        print()
    
    # 性能测试
    import time
    test_data = test_cases * 100
    
    start_time = time.time()
    results = translator.translate_batch(test_data)
    end_time = time.time()
    
    duration = end_time - start_time
    total_texts = len(test_data)
    rows_per_second = (total_texts / 2) / duration
    
    fully_chinese_count = sum(1 for text in results if all('\u4e00' <= c <= '\u9fff' for c in text.replace(' ', '')))
    
    print("=" * 50)
    print("性能统计:")
    print(f"   处理文本数: {total_texts}")
    print(f"   耗时: {duration:.3f} 秒")
    print(f"   速度: {rows_per_second:.1f} 行/秒")
    print(f"   完全中文: {fully_chinese_count}/{len(results)} ({(fully_chinese_count/len(results)*100):.1f}%)")
    print(f"   目标达成: {'是' if rows_per_second >= 4000 else '否'}")
    print(f"   质量达标: {'是' if fully_chinese_count == len(results) else '否'}")

if __name__ == "__main__":
    test_translation()