#!/usr/bin/env python3
"""
批量翻译效率测试
"""
from nllb_translator import NLLBTranslator
import time

def test_batch_efficiency():
    """测试批量翻译效率"""
    print("批量翻译效率测试")
    print("=" * 50)
    
    translator = NLLBTranslator()
    
    # 测试批量翻译效率
    test_texts = [
        'Hello world this is a test message',
        'Hola mundo, este es un mensaje de prueba', 
        'Bonjour le monde, cest un message de test',
        'Hallo Welt, das ist eine Testnachricht',
        'こんにちは、これはテストメッセージです',
        '안녕하세요 이것은 테스트 메시지입니다',
        'Привет мир, это тестовое сообщение',
        'Xin chào thế giới, đây là một tin nhắn kiểm tra'
    ]
    
    print(f'总文本数: {len(test_texts)}')
    
    start_time = time.time()
    results = translator.auto_translate_batch(test_texts)
    end_time = time.time()
    
    total_time = end_time - start_time
    speed = len(test_texts) / total_time
    
    print(f'耗时: {total_time:.2f}秒')
    print(f'速度: {speed:.1f} 文本/秒')
    
    # 检查中文跳过效果
    chinese_texts = [
        '你好世界，这是一个测试消息',
        '今天的天气很好，适合出去散步'
    ]
    
    print("\n中文跳过测试")
    print("=" * 30)
    
    start_time = time.time()
    chinese_results = translator.auto_translate_batch(chinese_texts)
    end_time = time.time()
    
    skipped_count = len([r for r in chinese_results if r == ""])
    
    print(f'中文文本数: {len(chinese_texts)}')
    print(f'跳过中文数: {skipped_count}')
    print(f'耗时: {end_time - start_time:.2f}秒')
    
    return speed, skipped_count

if __name__ == "__main__":
    speed, skipped_count = test_batch_efficiency()
    print(f"\n总结: 批量翻译速度 {speed:.1f} 文本/秒，成功跳过 {skipped_count} 个中文文本")