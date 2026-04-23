#!/usr/bin/env python3
"""
简单的NLLB翻译接口测试
"""
import requests
import time
import json

BASE_URL = "http://localhost:8001"

def test_health():
    """测试健康检查"""
    print("="*50)
    print("1. 健康检查测试")
    print("="*50)
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_single_translate():
    """测试单条翻译"""
    print("\n" + "="*50)
    print("2. 单条翻译测试")
    print("="*50)
    
    test_cases = [
        ("Hello world", "eng_Latn", "zho_Hans"),
        ("Good morning", "eng_Latn", "zho_Hans"),
        ("How are you?", "eng_Latn", "zho_Hans")
    ]
    
    for text, src_lang, tgt_lang in test_cases:
        print(f"\n原文: {text}")
        print(f"源语言: {src_lang} -> 目标语言: {tgt_lang}")
        
        payload = {
            "text": text,
            "source_lang": src_lang,
            "target_lang": tgt_lang
        }
        
        try:
            start = time.time()
            response = requests.post(f"{BASE_URL}/translate", json=payload, timeout=60)
            elapsed = time.time() - start
            
            print(f"状态码: {response.status_code}")
            print(f"耗时: {elapsed:.2f}秒")
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get("translated_text", result.get("text", ""))
                print(f"译文: {translated}")
            else:
                print(f"错误: {response.text}")
        except Exception as e:
            print(f"异常: {e}")

def test_batch_translate():
    """测试批量翻译"""
    print("\n" + "="*50)
    print("3. 批量翻译测试")
    print("="*50)
    
    texts = [
        "Good morning",
        "How are you?",
        "Thank you",
        "Goodbye"
    ]
    
    print(f"批量翻译 {len(texts)} 条文本...")
    
    payload = {
        "texts": texts,
        "source_lang": "eng_Latn",
        "target_lang": "zho_Hans"
    }
    
    try:
        start = time.time()
        response = requests.post(f"{BASE_URL}/translate/batch", json=payload, timeout=60)
        elapsed = time.time() - start
        
        print(f"状态码: {response.status_code}")
        print(f"总耗时: {elapsed:.2f}秒")
        
        if response.status_code == 200:
            result = response.json()
            translated = result.get("translated_texts", result.get("translations", []))
            
            print("\n翻译结果:")
            for i, (orig, trans) in enumerate(zip(texts, translated)):
                print(f"{i+1}. {orig} -> {trans}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"异常: {e}")

def test_chinese_skip():
    """测试中文跳过功能"""
    print("\n" + "="*50)
    print("4. 中文跳过测试")
    print("="*50)
    
    test_cases = [
        "这是一个中文测试",
        "Hello world",
        "混合English和中文"
    ]
    
    for text in test_cases:
        print(f"\n原文: {text}")
        
        payload = {
            "text": text,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/translate", json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get("translated_text", result.get("text", ""))
                print(f"译文: {translated}")
                
                if translated == text:
                    print("✅ 已跳过（保持原样）")
                else:
                    print("✅ 已翻译")
            else:
                print(f"错误: {response.text}")
        except Exception as e:
            print(f"异常: {e}")

if __name__ == "__main__":
    print("🚀 NLLB翻译接口简单测试")
    print(f"接口地址: {BASE_URL}")
    print()
    
    # 运行测试
    test_health()
    test_single_translate()
    test_batch_translate()
    test_chinese_skip()
    
    print("\n" + "="*50)
    print("✅ 测试完成")
    print("="*50)
