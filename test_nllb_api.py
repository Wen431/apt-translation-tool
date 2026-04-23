"""
NLLB翻译接口测试脚本
测试Docker FastAPI翻译服务
"""
import requests
import json
import time

API_URL = "http://localhost:8001"

def test_health():
    """测试健康检查接口"""
    print("\n=== 测试健康检查接口 ===")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"健康检查失败: {e}")
        return False

def test_translate_single():
    """测试单个文本翻译"""
    print("\n=== 测试单个文本翻译 ===")
    test_cases = [
        ("Hello, how are you?", "eng_Latn", "zho_Hans"),
        ("Good morning, everyone!", "eng_Latn", "zho_Hans"),
        ("This is a test sentence.", "eng_Latn", "zho_Hans"),
    ]
    
    for text, src, tgt in test_cases:
        try:
            payload = {
                "text": text,
                "source_lang": src,
                "target_lang": tgt
            }
            start = time.time()
            response = requests.post(f"{API_URL}/translate", json=payload, timeout=10)
            elapsed = time.time() - start
            
            print(f"\n原文: {text}")
            print(f"耗时: {elapsed:.3f}s")
            
            if response.status_code == 200:
                data = response.json()
                translated = data.get("translated_text", data.get("translatedText", data.get("text", "")))
                print(f"译文: {translated}")
            else:
                print(f"错误: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"翻译失败: {e}")

def test_translate_batch():
    """测试批量翻译"""
    print("\n=== 测试批量翻译 ===")
    texts = [
        "Hello, how are you?",
        "Good morning, everyone!",
        "This is a test sentence.",
        "The weather is nice today.",
        "I love programming.",
    ]
    
    try:
        payload = {
            "texts": texts,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        start = time.time()
        response = requests.post(f"{API_URL}/translate/batch", json=payload, timeout=30)
        elapsed = time.time() - start
        
        print(f"批量翻译 {len(texts)} 条文本")
        print(f"总耗时: {elapsed:.3f}s")
        print(f"平均耗时: {elapsed/len(texts):.3f}s/条")
        
        if response.status_code == 200:
            data = response.json()
            results = data.get("translated_texts", data.get("results", []))
            
            print("\n翻译结果:")
            for i, (original, translated) in enumerate(zip(texts, results), 1):
                print(f"{i}. {original} => {translated}")
        else:
            print(f"错误: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"批量翻译失败: {e}")

def test_languages():
    """测试不同语言对"""
    print("\n=== 测试不同语言对 ===")
    test_text = "Hello, how are you today?"
    
    language_pairs = [
        ("eng_Latn", "zho_Hans", "英译中"),
        ("eng_Latn", "jpn_Jpan", "英译日"),
        ("eng_Latn", "kor_Hang", "英译韩"),
        ("eng_Latn", "fra_Latn", "英译法"),
        ("eng_Latn", "deu_Latn", "英译德"),
        ("eng_Latn", "spa_Latn", "英译西"),
    ]
    
    for src, tgt, desc in language_pairs:
        try:
            payload = {
                "text": test_text,
                "source_lang": src,
                "target_lang": tgt
            }
            response = requests.post(f"{API_URL}/translate", json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                translated = data.get("translated_text", data.get("translatedText", data.get("text", "")))
                print(f"{desc}: {test_text} => {translated}")
            else:
                print(f"{desc}: 失败 - {response.status_code}")
        except Exception as e:
            print(f"{desc}: 错误 - {e}")

def main():
    print("=" * 60)
    print("NLLB翻译接口测试")
    print("=" * 60)
    print(f"测试地址: {API_URL}")
    
    # 测试健康检查
    if not test_health():
        print("\n[FAIL] API服务未运行，请先启动翻译服务")
        print("提示: 运行 start_local_nllb.py 或启动Docker容器")
        return
    
    print("\n[OK] API服务正常运行")
    
    # 测试单个翻译
    test_translate_single()
    
    # 测试批量翻译
    test_translate_batch()
    
    # 测试不同语言对
    test_languages()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
