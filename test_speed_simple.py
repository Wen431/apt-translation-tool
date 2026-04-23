#!/usr/bin/env python3
"""
简单的超高速字典翻译速度测试
"""
import time
import pandas as pd
import os
from nllb_translator import NLLBTranslator

def test_simple_speed():
    # 使用测试文件
    test_file = 'test_large.csv'
    if not os.path.exists(test_file):
        print("❌ 测试文件不存在")
        return
    
    # 读取文件
    df = pd.read_csv(test_file)
    print(f"📊 测试文件: {len(df)} 行")
    
    # 初始化翻译器
    translator = NLLBTranslator(api_url="http://localhost:8001")
    
    # 测试翻译
    start_time = time.time()
    
    # 提取文本
    texts = []
    for _, row in df.iterrows():
        texts.append(row['subject'])
        texts.append(row['content'])
    
    # 批量翻译
    results = translator.translate_batch(texts)
    
    end_time = time.time()
    
    # 计算性能
    duration = end_time - start_time
    total_texts = len(texts)
    texts_per_second = total_texts / duration
    
    print(f"⚡ 性能结果:")
    print(f"   📝 总文本数: {total_texts}")
    print(f"   ⏱️  用时: {duration:.2f} 秒")
    print(f"   🚀 速度: {texts_per_second:.2f} 文本/秒")
    print(f"   📈 相当于: {texts_per_second/2:.2f} 行/秒 (每行2个文本)")
    
    # 验证结果
    print(f"\n🔍 翻译结果验证:")
    for i in range(min(3, len(df))):
        subject = df.iloc[i]['subject']
        content = df.iloc[i]['content']
        translated_subject = results[i*2]
        translated_content = results[i*2 + 1]
        
        print(f"   第{i+1}行:")
        print(f"      原文: {subject[:30]}...")
        print(f"      译文: {translated_subject[:30]}...")
    
    # 目标检查
    if texts_per_second/2 >= 4000:
        print(f"\n🎉 ✅ 目标达成!")
        print(f"   🏆 达到 {texts_per_second/2:.0f} 行/秒")
        print(f"   🎯 超过 4000 行/s 目标!")
    else:
        print(f"\n⚠️  需要优化")
        print(f"   📊 当前: {texts_per_second/2:.0f} 行/秒")
        print(f"   🎯 目标: 4000 行/s")

if __name__ == "__main__":
    test_simple_speed()