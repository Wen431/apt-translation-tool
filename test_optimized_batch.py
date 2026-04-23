"""
测试优化版NLLB翻译逻辑
直接测试 smart_translate_batch 函数的正确性
"""

import sys
import time

# 导入优化版的翻译函数
from optimized_nllb_fixed import smart_translate_batch, translation_cache, normalize_cache_key

def test_batch_order():
    """测试批量翻译顺序是否正确"""
    print("\n" + "=" * 60)
    print("测试1：批量翻译顺序保证")
    print("=" * 60)
    
    test_cases = [
        ("Hello, how are you?", "你好，你好吗？"),
        ("Good morning, everyone!", "大家早上好！"),
        ("This is a test sentence.", "这是一句测试句子。"),
        ("The weather is nice today.", "今天天气很好。"),
        ("I love programming.", "我喜欢编程。"),
    ]
    
    texts = [tc[0] for tc in test_cases]
    expected = [tc[1] for tc in test_cases]
    
    print(f"\n输入 {len(texts)} 条文本：")
    for i, text in enumerate(texts, 1):
        print(f"  {i}. {text}")
    
    print("\n正在翻译...")
    start = time.time()
    results = smart_translate_batch(texts)
    elapsed = time.time() - start
    
    print(f"\n翻译完成，耗时: {elapsed:.3f}s")
    print("\n翻译结果：")
    
    all_correct = True
    for i, (original, translated) in enumerate(zip(texts, results), 1):
        match = "[OK]" if translated == expected[i-1] else "[FAIL]"
        if translated != expected[i-1]:
            all_correct = False
        print(f"  {i}. {match} {original}")
        print(f"     => {translated}")
        if translated != expected[i-1]:
            print(f"     期望: {expected[i-1]}")
    
    if all_correct:
        print("\n[OK] 顺序测试通过！翻译结果与预期完全匹配")
    else:
        print("\n[FAIL] 顺序测试失败！翻译结果顺序有误")
    
    return all_correct

def test_cache_normalization():
    """测试缓存键规范化"""
    print("\n" + "=" * 60)
    print("测试2：缓存键规范化")
    print("=" * 60)
    
    test_cases = [
        "Hello, how are you?",
        "hello, how are you?",
        "  Hello, how are you?  ",
        "HELLO, HOW ARE YOU?",
    ]
    
    print("\n测试不同格式的相同文本：")
    cache_key1 = normalize_cache_key(test_cases[0])
    
    for i, text in enumerate(test_cases, 1):
        cache_key = normalize_cache_key(text)
        is_same = cache_key == cache_key1
        match = "[OK]" if is_same else "[FAIL]"
        print(f"  {i}. {match} '{text}'")
        print(f"       缓存键: '{cache_key}'")
    
    all_same = all(normalize_cache_key(tc) == cache_key1 for tc in test_cases)
    
    if all_same:
        print("\n[OK] 缓存键规范化测试通过！相同内容的不同格式产生相同缓存键")
    else:
        print("\n[FAIL] 缓存键规范化测试失败！")
    
    return all_same

def test_performance():
    """测试翻译性能"""
    print("\n" + "=" * 60)
    print("测试3：翻译性能")
    print("=" * 60)
    
    # 清理缓存
    translation_cache.clear()
    
    # 准备测试数据
    texts = [
        "Hello, how are you?",
        "Good morning, everyone!",
        "This is a test sentence.",
        "The weather is nice today.",
        "I love programming.",
        "Nice to meet you!",
        "Thank you very much.",
        "See you tomorrow.",
        "Welcome to our service.",
        "How can I help you?",
    ]
    
    print(f"\n第一轮翻译（{len(texts)}条，无缓存）：")
    start = time.time()
    results1 = smart_translate_batch(texts)
    elapsed1 = time.time() - start
    print(f"  耗时: {elapsed1:.3f}s")
    print(f"  速度: {len(texts)/elapsed1:.1f} 条/秒")
    
    print(f"\n第二轮翻译（{len(texts)}条，命中缓存）：")
    start = time.time()
    results2 = smart_translate_batch(texts)
    elapsed2 = time.time() - start
    print(f"  耗时: {elapsed2:.3f}s")
    print(f"  速度: {len(texts)/elapsed2:.1f} 条/秒")
    
    speedup = elapsed1 / elapsed2 if elapsed2 > 0 else 0
    print(f"\n性能提升: {speedup:.1f}x")
    
    # 验证两次结果一致
    if results1 == results2:
        print("[OK] 结果一致性测试通过！")
        return True
    else:
        print("[FAIL] 结果一致性测试失败！")
        return False

def test_empty_and_none():
    """测试空值和None处理"""
    print("\n" + "=" * 60)
    print("测试4：空值和None处理")
    print("=" * 60)
    
    test_cases = [
        [],
        [""],
        ["Hello", "", "World"],
        ["", ""],
    ]
    
    all_pass = True
    for i, texts in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {texts}")
        try:
            results = smart_translate_batch(texts)
            if len(results) == len(texts):
                print(f"  [OK] 结果数量正确: {len(results)}")
            else:
                print(f"  [FAIL] 结果数量错误: 期望{len(texts)}, 得到{len(results)}")
                all_pass = False
        except Exception as e:
            print(f"  [FAIL] 异常: {e}")
            all_pass = False
    
    if all_pass:
        print("\n[OK] 空值处理测试通过！")
    else:
        print("\n[FAIL] 空值处理测试失败！")
    
    return all_pass

def main():
    print("=" * 60)
    print("优化版NLLB翻译逻辑测试")
    print("=" * 60)
    
    results = []
    
    # 执行测试
    results.append(("批量翻译顺序", test_batch_order()))
    results.append(("缓存键规范化", test_cache_normalization()))
    results.append(("翻译性能", test_performance()))
    results.append(("空值处理", test_empty_and_none()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status} - {name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("[SUCCESS] 所有测试通过！优化版本工作正常")
    else:
        print("[WARNING] 部分测试失败，需要进一步调试")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
