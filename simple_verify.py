#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from optimized_translation import OptimizedTranslator

def simple_verify():
    translator = OptimizedTranslator()
    
    # 关键测试案例
    test_cases = [
        "Hello World",
        "This is a test", 
        "Computer Science",
        "Machine Learning and AI",
        "Performance Optimization",
        "Artificial intelligence"
    ]
    
    print("验证100%中文输出:")
    print("=" * 50)
    
    all_chinese = True
    mixed_found = False
    
    for i, text in enumerate(test_cases, 1):
        translated = translator.translate_single(text)
        
        # 检查是否完全中文
        is_chinese = all('\u4e00' <= c <= '\u9fff' or c in '，。！？、；：""''（）【】《》…—·' or c.isspace() for c in translated)
        
        # 检查是否有英文字符
        has_english = any(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in translated)
        
        is_mixed = has_english and any('\u4e00' <= c <= '\u9fff' for c in translated)
        
        if not is_chinese:
            all_chinese = False
        if is_mixed:
            mixed_found = True
        
        status = "OK" if is_chinese and not is_mixed else "ERROR"
        print(f"{i}. {status} 原文: {text}")
        print(f"   译文: {translated}")
        print(f"   纯中文: {is_chinese}, 含英文: {has_english}, 混合: {is_mixed}")
        print()
    
    # 性能测试
    import time
    test_data = test_cases * 100  # 600个文本
    
    start_time = time.time()
    results = translator.translate_batch(test_data)
    end_time = time.time()
    
    duration = end_time - start_time
    total_texts = len(test_data)
    rows_per_second = (total_texts / 2) / duration
    
    # 最终验证
    final_chinese = 0
    final_mixed = 0
    
    for result in results:
        has_chinese = any('\u4e00' <= c <= '\u9fff' for c in result)
        has_english = any(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in result)
        is_mixed = has_chinese and has_english
        
        if has_chinese and not has_english:
            final_chinese += 1
        if is_mixed:
            final_mixed += 1
    
    print("=" * 50)
    print("最终结果:")
    print(f"所有测试100%中文: {all_chinese}")
    print(f"发现混合内容: {mixed_found}")
    print(f"最终纯中文数: {final_chinese}/{total_texts}")
    print(f"最终混合数: {final_mixed}/{total_texts}")
    print(f"中文纯度: {(final_chinese/total_texts*100):.1f}%")
    print(f"翻译速度: {rows_per_second:.1f} 行/秒")
    
    perfect = all_chinese and not mixed_found and final_chinese == total_texts and final_mixed == 0
    
    print("=" * 50)
    print("结论:")
    if perfect:
        print("完美达成目标:")
        print("- 100%中文输出")
        print("- 无中英文混合") 
        print("- 高速度翻译")
    else:
        print("存在问题:")
        if not all_chinese:
            print("- 非中文输出")
        if mixed_found:
            print("- 混合内容")
        if final_mixed > 0:
            print("- 最终结果混合")
    
    return perfect

if __name__ == "__main__":
    simple_verify()