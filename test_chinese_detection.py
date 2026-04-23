#!/usr/bin/env python3
"""
测试中文检测优化效果
"""
import sys
from translate_csv import detect_lang

def test_detect_lang():
    test_cases = [
        ("纯中文", "这是一个测试文本，应该被识别为中文并跳过翻译。", True),
        ("混合中文", "Hello world 这是一个混合文本。", True),
        ("简短中文", "你好", True),
        ("英文", "This is a test message in English.", False),
        ("少量中文", "Hello world 中文", False),
        ("空文本", "", True),
        ("中文带标点", "你好，世界！今天天气很好。", True),
        ("长英文", "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.", False),
        ("中文关键词", "我需要你的帮助", True),
        ("混合少量", "The user said: 你好", True),
    ]
    
    print("=" * 60)
    print("中文检测优化测试")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for name, text, should_skip in test_cases:
        src, tgt = detect_lang(text, "")
        is_skipped = (src is None and tgt is None)
        
        if is_skipped == should_skip:
            status = "✓ PASS"
            passed += 1
        else:
            status = "✗ FAIL"
            failed += 1
        
        print(f"\n{status} - {name}")
        print(f"  文本: {text[:50]}{'...' if len(text) > 50 else ''}")
        print(f"  预期跳过: {should_skip}, 实际跳过: {is_skipped}")
        if not is_skipped:
            print(f"  检测到: {src} -> {tgt}")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return failed == 0

if __name__ == "__main__":
    success = test_detect_lang()
    sys.exit(0 if success else 1)
