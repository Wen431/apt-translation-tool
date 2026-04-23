#!/usr/bin/env python3
"""
测试Azure翻译器
"""
import sys
from azure_translator import AzureTranslator

def test_azure_translator():
    print("=" * 60)
    print("测试Azure翻译器")
    print("=" * 60)
    
    # 初始化翻译器
    translator = AzureTranslator()
    
    # 检查API健康状态
    print("\n1. 检查Azure连接...")
    if translator.check_health():
        print("   ✓ Azure连接正常")
    else:
        print("   ✗ Azure连接失败")
        return False
    
    # 测试单条翻译（英文）
    print("\n2. 测试英文翻译...")
    test_en = "This is a test message in English."
    result = translator.translate(test_en)
    print(f"   原文: {test_en}")
    print(f"   译文: {result}")
    
    # 测试中文跳过
    print("\n3. 测试中文跳过...")
    test_zh = "这是一个测试消息。"
    result_zh = translator.translate(test_zh)
    print(f"   原文: {test_zh}")
    print(f"   译文: {result_zh}")
    if result_zh == test_zh:
        print("   ✓ 中文正确跳过")
    else:
        print("   ✗ 中文未跳过")
    
    # 测试批量翻译
    print("\n4. 测试批量翻译...")
    batch_texts = [
        "Hello world",
        "这是中文",
        "How are you?",
        "你好"
    ]
    results = translator.translate_batch(batch_texts)
    for i, (orig, trans) in enumerate(zip(batch_texts, results)):
        print(f"   [{i+1}] {orig} -> {trans}")
    
    # 测试混合批量翻译
    print("\n5. 测试混合批量翻译...")
    items = [
        {"text": "Hello", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
        {"text": "世界", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
        {"text": "Test", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
    ]
    results = translator.translate_mixed_batch(items)
    for i, (item, result) in enumerate(zip(items, results)):
        print(f"   [{i+1}] {item['text']} -> {result}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_azure_translator()
