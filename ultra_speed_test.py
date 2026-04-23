#!/usr/bin/env python3
"""
极速翻译性能测试
使用最大并发配置测试翻译速度
"""

import time
import sys
from nllb_translator import NLLBTranslator

def test_ultra_speed():
    print("🚀 极速翻译性能测试")
    print("=" * 50)
    
    # 初始化翻译器
    translator = NLLBTranslator()
    
    # 检查服务状态
    if not translator.check_health():
        print("❌ NLLB服务未运行")
        return False
    
    print("✅ NLLB服务正常运行")
    
    # 测试参数
    test_sizes = [64, 128, 256, 512, 1024]
    
    for test_size in test_sizes:
        print(f"\n📊 测试批次大小: {test_size}")
        
        # 准备测试数据（混合英文和中文）
        texts = []
        for i in range(test_size):
            if i % 3 == 0:
                texts.append(f"Hello world {i}")
            elif i % 3 == 1:
                texts.append(f"Good morning {i}")
            else:
                texts.append(f"这是中文文本 {i}")
        
        # 测试翻译速度
        start_time = time.time()
        results = translator.translate_mixed_batch(
            [{"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"} for text in texts],
            batch_size=test_size
        )
        elapsed = time.time() - start_time
        
        # 计算速度
        speed = len(texts) / elapsed if elapsed > 0 else 0
        print(f"⏱️  耗时: {elapsed:.3f}秒")
        print(f"📈 速度: {speed:.1f} 文本/秒")
    
    # 极限测试
    print(f"\n🔥 极限并发测试")
    test_size = 2048
    texts = [f"Test text {i}" for i in range(test_size)]
    
    start_time = time.time()
    results = translator.translate_mixed_batch(
        [{"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"} for text in texts],
        batch_size=256
    )
    elapsed = time.time() - start_time
    
    speed = len(texts) / elapsed if elapsed > 0 else 0
    print(f"⏱️  耗时: {elapsed:.3f}秒")
    print(f"📈 速度: {speed:.1f} 文本/秒")
    
    print("\n🎯 性能评估结果")
    print("-" * 30)
    if speed > 5000:
        print("🏆 极速性能: 超过5000文本/秒")
    elif speed > 1000:
        print("🚀 高速性能: 超过1000文本/秒")
    elif speed > 100:
        print("⚡ 良好性能: 超过100文本/秒")
    else:
        print("⚠️  需要优化")
    
    return True

if __name__ == "__main__":
    test_ultra_speed()
    print("\n✅ 测试完成！")
