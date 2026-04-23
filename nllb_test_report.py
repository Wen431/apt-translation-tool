#!/usr/bin/env python3
"""
NLLB翻译接口快速测试报告
"""
import requests
import time
import json
from datetime import datetime

BASE_URL = "http://localhost:8001"

def generate_report():
    """生成测试报告"""
    print("="*70)
    print("📋 NLLB翻译接口测试报告")
    print("="*70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"接口地址: {BASE_URL}")
    print("="*70)
    
    # 测试结果收集
    results = {
        "健康检查": False,
        "单条翻译": False,
        "批量翻译": False,
        "中文跳过": False
    }
    
    # 1. 健康检查测试
    print("\n🔍 [1/4] 健康检查测试")
    print("-" * 70)
    try:
        start = time.time()
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        elapsed = time.time() - start
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 健康检查成功")
            print(f"   状态码: {response.status_code}")
            print(f"   响应时间: {elapsed:.2f}秒")
            print(f"   服务状态: {data.get('status', 'unknown')}")
            print(f"   缓存大小: {data.get('cache_size', 'N/A')}")
            print(f"   最大工作线程: {data.get('max_workers', 'N/A')}")
            results["健康检查"] = True
        else:
            print(f"❌ 健康检查失败 - 状态码: {response.status_code}")
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
    
    # 2. 单条翻译测试
    print("\n🔍 [2/4] 单条翻译测试")
    print("-" * 70)
    test_texts = ["Hello world", "Good morning", "Thank you"]
    success_count = 0
    total_time = 0
    
    for i, text in enumerate(test_texts, 1):
        try:
            payload = {
                "text": text,
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            start = time.time()
            response = requests.post(f"{BASE_URL}/translate", json=payload, timeout=60)
            elapsed = time.time() - start
            total_time += elapsed
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get("translated_text", result.get("text", ""))
                print(f"✅ 测试{i}: '{text}' -> '{translated}' ({elapsed:.2f}秒)")
                success_count += 1
            else:
                print(f"❌ 测试{i}: 状态码 {response.status_code}")
        except Exception as e:
            print(f"❌ 测试{i}: 异常 {e}")
    
    if success_count == len(test_texts):
        print(f"✅ 单条翻译测试通过 ({success_count}/{len(test_texts)})")
        print(f"   平均响应时间: {total_time/len(test_texts):.2f}秒")
        results["单条翻译"] = True
    else:
        print(f"⚠️  单条翻译测试部分通过 ({success_count}/{len(test_texts)})")
    
    # 3. 批量翻译测试
    print("\n🔍 [3/4] 批量翻译测试")
    print("-" * 70)
    batch_texts = ["Hello", "World", "Good", "Morning", "Thank", "You"]
    
    try:
        payload = {
            "texts": batch_texts,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        start = time.time()
        response = requests.post(f"{BASE_URL}/translate/batch", json=payload, timeout=60)
        elapsed = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            translated = result.get("translated_texts", result.get("translations", []))
            print(f"✅ 批量翻译成功")
            print(f"   翻译数量: {len(batch_texts)} 条")
            print(f"   总耗时: {elapsed:.2f}秒")
            print(f"   平均耗时: {elapsed/len(batch_texts):.2f}秒/条")
            print(f"   吞吐量: {len(batch_texts)/elapsed:.2f}条/秒")
            print(f"   结果示例: {batch_texts[0]} -> {translated[0]}")
            results["批量翻译"] = True
        else:
            print(f"❌ 批量翻译失败 - 状态码: {response.status_code}")
            print(f"   错误信息: {response.text}")
    except Exception as e:
        print(f"❌ 批量翻译异常: {e}")
    
    # 4. 中文跳过测试
    print("\n🔍 [4/4] 中文跳过测试")
    print("-" * 70)
    chinese_tests = [
        ("这是一个中文测试", True),
        ("Hello world", False),
        ("混合English和中文", False)
    ]
    
    skip_correct = 0
    for text, should_skip in chinese_tests:
        try:
            payload = {
                "text": text,
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            response = requests.post(f"{BASE_URL}/translate", json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get("translated_text", result.get("text", ""))
                is_skipped = (translated == text)
                
                if is_skipped == should_skip:
                    action = "跳过" if is_skipped else "翻译"
                    print(f"✅ '{text[:15]}...' - 正确{action}")
                    skip_correct += 1
                else:
                    print(f"❌ '{text[:15]}...' - 行为不正确")
        except Exception as e:
            print(f"❌ '{text[:15]}...' - 异常: {e}")
    
    if skip_correct == len(chinese_tests):
        print(f"✅ 中文跳过测试通过 ({skip_correct}/{len(chinese_tests)})")
        results["中文跳过"] = True
    else:
        print(f"⚠️  中文跳过测试部分通过 ({skip_correct}/{len(chinese_tests)})")
    
    # 生成总结
    print("\n" + "="*70)
    print("📊 测试总结")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_flag in results.items():
        status = "✅ 通过" if passed_flag else "❌ 失败"
        print(f"{test_name:<20} {status}")
    
    print("-"*70)
    print(f"总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！NLLB翻译接口工作正常。")
    elif passed >= total * 0.5:
        print("✅ 核心功能正常，部分测试未通过。")
    else:
        print("❌ 存在严重问题，请检查服务状态。")
    
    print("="*70)
    
    return passed == total

if __name__ == "__main__":
    try:
        success = generate_report()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
        exit(130)
