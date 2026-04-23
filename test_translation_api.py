#!/usr/bin/env python3
"""
测试翻译API是否正常工作
"""
import sys
from nllb_translator import NLLBTranslator

def test_translation():
    print("=" * 60)
    print("测试翻译API")
    print("=" * 60)
    
    # 初始化翻译器
    translator = NLLBTranslator()
    
    # 检查API健康状态
    print("\n1. 检查API连接...")
    if translator.check_health():
        print("   ✓ API连接正常")
    else:
        print("   ✗ API连接失败")
        return False
    
    # 测试单条翻译
    print("\n2. 测试单条翻译...")
    test_text = "This is a test message in English."
    result = translator.translate(test_text)
    print(f"   原文: {test_text}")
    print(f"   译文: {result}")
    
    # 测试批量翻译
    print("\n3. 测试批量翻译...")
    batch_texts = [
        "Hello world",
        "This is a test",
        "How are you?"
    ]
    results = translator.translate_batch(batch_texts)
    for i, (orig, trans) in enumerate(zip(batch_texts, results)):
        print(f"   [{i+1}] {orig} -> {trans}")
    
    # 测试混合批量翻译
    print("\n4. 测试混合批量翻译...")
    items = [
        {"text": "Hello", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
        {"text": "World", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
    ]
    results = translator.translate_mixed_batch(items)
    for i, (item, result) in enumerate(zip(items, results)):
        print(f"   [{i+1}] {item['text']} -> {result}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_translation()
