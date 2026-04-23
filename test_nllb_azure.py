#!/usr/bin/env python3
"""
测试NLLB服务（Azure后端）
"""
import requests
import json

def test_nllb_service():
    print("=" * 60)
    print("测试NLLB服务（Azure后端）")
    print("=" * 60)
    
    base_url = "http://localhost:8001"
    
    # 1. 测试健康检查
    print("\n1. 测试健康检查...")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.json()}")
    except Exception as e:
        print(f"   错误: {e}")
        return False
    
    # 2. 测试英文翻译
    print("\n2. 测试英文翻译...")
    try:
        payload = {
            "text": "This is a test message in English.",
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        response = requests.post(f"{base_url}/translate", json=payload)
        result = response.json()
        print(f"   原文: {payload['text']}")
        print(f"   译文: {result.get('translated_text', '')}")
    except Exception as e:
        print(f"   错误: {e}")
        return False
    
    # 3. 测试中文跳过
    print("\n3. 测试中文跳过...")
    try:
        payload = {
            "text": "这是一个测试消息。",
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        response = requests.post(f"{base_url}/translate", json=payload)
        result = response.json()
        print(f"   原文: {payload['text']}")
        print(f"   译文: {result.get('translated_text', '')}")
        if result.get('translated_text') == payload['text']:
            print("   [OK] 中文正确跳过")
        else:
            print("   [WARNING] 中文未跳过")
    except Exception as e:
        print(f"   错误: {e}")
        return False
    
    # 4. 测试批量翻译
    print("\n4. 测试批量翻译...")
    try:
        payload = {
            "texts": ["Hello", "World", "你好", "测试"],
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        response = requests.post(f"{base_url}/translate/batch", json=payload)
        result = response.json()
        translations = result.get('translated_texts', [])
        for i, (orig, trans) in enumerate(zip(payload['texts'], translations)):
            print(f"   [{i+1}] {orig} -> {trans}")
    except Exception as e:
        print(f"   错误: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    return True

if __name__ == "__main__":
    test_nllb_service()
