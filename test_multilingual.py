#!/usr/bin/env python3
"""
多语言翻译测试脚本
测试各种语言文本的翻译效果
"""
import sys
import time
from nllb_translator import NLLBTranslator

def test_multilingual_detection():
    """测试多语言检测功能"""
    print("=" * 60)
    print("多语言检测测试")
    print("=" * 60)
    
    # 创建翻译器
    translator = NLLBTranslator()
    
    # 测试各种语言的文本
    test_texts = [
        # 中文（应该被检测为中文并跳过）
        "你好世界，这是一个测试消息",
        "今天的天气很好，适合出去散步",
        
        # 英文（应该被检测为英文并翻译）
        "Hello world this is a test message",
        "The weather is nice today, perfect for a walk",
        
        # 日语（应该被检测为日语）
        "こんにちは、これはテストメッセージです",
        "今日の天気は良いですね、散歩に適しています",
        
        # 西班牙语（应该被检测为西班牙语）
        "Hola mundo, este es un mensaje de prueba",
        "El clima está bueno hoy, perfecto para caminar",
        
        # 法语（应该被检测为法语）
        "Bonjour le monde, c'est un message de test",
        "La météo est bonne aujourd'hui, parfaite pour marcher",
        
        # 德语（应该被检测为德语）
        "Hallo Welt, das ist eine Testnachricht",
        "Wetter ist heute gut, perfekt zum Spazieren gehen",
        
        # 韩语（应该被检测为韩语）
        "안녕하세요 이것은 테스트 메시지입니다",
        "오늘 날씨가 좋아 산책하기에 딱 좋습니다",
        
        # 俄语（应该被检测为俄语）
        "Привет мир, это тестовое сообщение",
        "Погода сегодня хорошая, идеально для прогулки",
        
        # 越南语（应该被检测为越南语）
        "Xin chào thế giới, đây là một tin nhắn kiểm tra",
        "Thời tiết hôm nay đẹp, rất phù hợp để đi dạo",
    ]
    
    print(f"{'序号':>3} | {'原文':<50} | {'检测语言':<10}")
    print("-" * 80)
    
    for i, text in enumerate(test_texts):
        detected_lang = translator.detect_language(text)
        lang_name = get_language_name(detected_lang)
        needs_trans = translator.needs_translation(text)
        
        print(f"{i+1:>3} | {text[:50]:<50} | {lang_name:<10} ({'需要翻译' if needs_trans else '跳过'})")
    
    return test_texts

def test_multilingual_translation():
    """测试多语言翻译功能"""
    print("\n" + "=" * 60)
    print("多语言翻译测试")
    print("=" * 60)
    
    translator = NLLBTranslator()
    
    # 测试文本（排除中文）
    test_texts = [
        "Hello world this is a test message",
        "Hola mundo, este es un mensaje de prueba",
        "Bonjour le monde, c'est un message de test",
        "Hallo Welt, das ist eine Testnachricht",
        "こんにちは、これはテストメッセージです",
        "안녕하세요 이것은 테스트 메시지입니다",
        "Привет мир, это тестовое сообщение",
        "Xin chào thế giới, đây là một tin nhắn kiểm tra",
    ]
    
    print(f"{'序号':>3} | {'原文':<40} | {'翻译结果':<40}")
    print("-" * 85)
    
    start_time = time.time()
    successful_translations = 0
    
    for i, text in enumerate(test_texts):
        try:
            result = translator.auto_translate_text(text)
            detected_lang = translator.detect_language(text)
            lang_name = get_language_name(detected_lang)
            
            print(f"{i+1:>3} | {text[:40]:<40} | {result[:40]:<40}")
            successful_translations += 1
        except Exception as e:
            print(f"{i+1:>3} | {text[:40]:<40} | [翻译失败: {e}]")
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n翻译完成:")
    print(f"  - 总文本数: {len(test_texts)}")
    print(f"  - 成功翻译: {successful_translations}")
    print(f"  - 失败数: {len(test_texts) - successful_translations}")
    print(f"  - 耗时: {duration:.2f}秒")
    print(f"  - 速度: {len(test_texts)/duration:.1f} 文本/秒")
    
    return successful_translations == len(test_texts)

def test_batch_translation():
    """测试批量翻译功能"""
    print("\n" + "=" * 60)
    print("批量翻译测试")
    print("=" * 60)
    
    translator = NLLBTranslator()
    
    # 混合语言的批量测试
    test_texts = [
        "你好世界，这是一个测试消息",  # 中文（应该跳过）
        "Hello world this is a test message",  # 英文
        "Hola mundo, este es un mensaje de prueba",  # 西班牙语
        "Bonjour le monde, c'est un message de test",  # 法语
        "Hallo Welt, das ist eine Testnachricht",  # 德语
        "こんにちは、これはテストメッセージです",  # 日语
        "今天的天气很好，适合出去散步",  # 中文（应该跳过）
        "The weather is nice today, perfect for a walk",  # 英文
    ]
    
    print(f"{'序号':>3} | {'原文':<50} | {'翻译结果':<50}")
    print("-" * 105)
    
    start_time = time.time()
    
    try:
        results = translator.auto_translate_batch(test_texts)
        
        for i, (original, result) in enumerate(zip(test_texts, results)):
            detected_lang = translator.detect_language(original)
            lang_name = get_language_name(detected_lang)
            
            print(f"{i+1:>3} | {original[:50]:<50} | {result[:50]:<50}")
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n批量翻译完成:")
        print(f"  - 总文本数: {len(test_texts)}")
        print(f"  - 耗时: {duration:.2f}秒")
        print(f"  - 速度: {len(test_texts)/duration:.1f} 文本/秒")
        
        # 验证中文文本是否被跳过
        skipped_count = 0
        for i, (original, result) in enumerate(zip(test_texts, results)):
            if original == result:  # 中文应该被跳过，结果等于原文
                skipped_count += 1
        
        print(f"  - 跳过中文数: {skipped_count}")
        
        return True
    except Exception as e:
        print(f"批量翻译失败: {e}")
        return False

def get_language_name(lang_code):
    """获取语言名称"""
    language_names = {
        'zh': '中文',
        'en': '英文',
        'es': '西班牙语',
        'fr': '法语',
        'de': '德语',
        'ja': '日语',
        'ko': '韩语',
        'ru': '俄语',
        'pt': '葡萄牙语',
        'it': '意大利语',
        'ar': '阿拉伯语',
        'hi': '印地语',
        'th': '泰语',
        'vi': '越南语',
        'nl': '荷兰语',
        'sv': '瑞典语',
        'da': '丹麦语',
        'no': '挪威语',
        'fi': '芬兰语',
        'pl': '波兰语',
        'tr': '土耳其语',
    }
    return language_names.get(lang_code, '未知')

def main():
    """主测试函数"""
    print("多语言翻译器测试")
    print("当前API地址:", NLLBTranslator().api_url)
    
    # 检查翻译服务状态
    translator = NLLBTranslator()
    if not translator.check_health():
        print("⚠️  翻译服务不可用，请确保 NLLB 服务正在运行")
        return False
    
    print("✅ 翻译服务状态正常")
    
    # 运行测试
    try:
        # 测试1: 多语言检测
        test_multilingual_detection()
        
        # 测试2: 单个文本翻译
        translation_success = test_multilingual_translation()
        
        # 测试3: 批量翻译
        batch_success = test_batch_translation()
        
        print("\n" + "=" * 60)
        print("测试总结")
        print("=" * 60)
        print(f"单文本翻译: {'✅ 成功' if translation_success else '❌ 失败'}")
        print(f"批量翻译: {'✅ 成功' if batch_success else '❌ 失败'}")
        
        if translation_success and batch_success:
            print("🎉 所有测试通过！多语言翻译功能正常工作")
            return True
        else:
            print("⚠️  部分测试失败，请检查翻译服务")
            return False
            
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)