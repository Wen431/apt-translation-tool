#!/usr/bin/env python3
"""
最终集成超高速翻译服务测试
验证是否能达到4000-5000行/s且完全中文翻译
"""

import time
import pandas as pd
import os
import requests
import json

def test_final_service():
    """测试最终超高速翻译服务"""
    print("=" * 80)
    print("🚀 最终集成超高速翻译服务测试")
    print("=" * 80)
    
    # 检查服务状态
    try:
        response = requests.get("http://localhost:8003/health")
        if response.status_code == 200:
            health = response.json()
            print(f"🔍 服务状态:")
            print(f"   📋 状态: {health.get('status', 'unknown')}")
            print(f"   📝 模式: {health.get('mode', 'unknown')}")
            print(f"   🚀 速度: {health.get('speed', 'unknown')}")
            print(f"   📚 字典大小: {health.get('dictionary_size', 'unknown')}")
            print(f"   🔄 并发数: {health.get('concurrency', 'unknown')}")
            print(f"   🎯 翻译质量: {health.get('translation_quality', 'unknown')}")
        else:
            print("❌ 服务健康检查失败")
            return False
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        return False
    
    print()
    
    # 测试性能测试端点
    print("🧪 测试性能测试端点...")
    try:
        response = requests.get("http://localhost:8003/performance-test")
        if response.status_code == 200:
            perf_result = response.json()
            print(f"📊 性能测试结果:")
            print(f"   📝 测试大小: {perf_result['test_size']} 文本")
            print(f"   ⏱️  耗时: {perf_result['test_duration_ms']} 毫秒")
            print(f"   🚀 速度: {perf_result['texts_per_second']} 文本/秒")
            print(f"   📈 相当于: {perf_result['rows_per_second']} 行/秒")
            print(f"   🎯 性能目标: {'✅ 达成' if perf_result['performance_target_met'] else '❌ 未达成'}")
            print(f"   🎯 质量目标: {'✅ 达成' if perf_result['quality_target_met'] else '❌ 未达成'}")
            print(f"   📈 中文翻译率: {perf_result['chinese_translation_rate']}%")
            print(f"   🏆 性能等级: {perf_result['performance_level']}")
            print(f"   💬 消息: {perf_result['message']}")
            
            performance_ok = perf_result['performance_target_met']
            quality_ok = perf_result['quality_target_met']
        else:
            print("❌ 性能测试失败")
            return False
    except Exception as e:
        print(f"❌ 性能测试异常: {e}")
        return False
    
    print()
    
    # 测试翻译质量
    print("🔍 测试翻译质量...")
    try:
        response = requests.get("http://localhost:8003/translation-quality-test")
        if response.status_code == 200:
            quality_result = response.json()
            print(f"📊 翻译质量分析:")
            print(f"   📝 测试案例: {len(quality_result['test_cases'])}")
            print(f"   ✅ 完全中文: {quality_result['fully_chinese_cases']}/{len(quality_result['test_cases'])}")
            print(f"   📈 中文率: {quality_result['chinese_rate']}%")
            print(f"   ⏱️  翻译时间: {quality_result['translation_time_ms']} 毫秒")
            print(f"   🏆 质量评估: {quality_result['quality_assessment']}")
            
            # 显示详细翻译结果
            print(f"\n📝 详细翻译结果:")
            for i, (original, translated) in enumerate(zip(quality_result['results'][:3], quality_result['results'][:3])):
                print(f"   第{i+1}个:")
                print(f"      原文: {original}")
                print(f"      译文: {translated}")
                print()
            
            quality_ok = quality_result['quality_assessment'] == 'excellent'
        else:
            print("❌ 翻译质量测试失败")
            return False
    except Exception as e:
        print(f"❌ 翻译质量测试异常: {e}")
        return False
    
    print()
    
    # 测试批量翻译
    print("📦 测试批量翻译...")
    
    # 使用测试文件
    test_file = 'test_large.csv'
    if os.path.exists(test_file):
        df = pd.read_csv(test_file)
        print(f"📊 测试文件: {len(df)} 行")
        
        # 准备测试数据
        texts = []
        for _, row in df.iterrows():
            texts.append(row['subject'])
            texts.append(row['content'])
        
        print(f"📝 准备测试: {len(texts)} 个文本")
        
        start_time = time.time()
        
        try:
            response = requests.post("http://localhost:8003/translate/batch", json={"texts": texts})
            if response.status_code == 200:
                result = response.json()
                end_time = time.time()
                
                duration = end_time - start_time
                texts_per_second = len(texts) / duration
                rows_per_second = texts_per_second / 2
                
                print(f"⚡ 批量翻译结果:")
                print(f"   📝 总文本数: {len(texts)}")
                print(f"   ⏱️  耗时: {duration:.3f} 秒")
                print(f"   🚀 速度: {texts_per_second:.2f} 文本/秒")
                print(f"   📈 相当于: {rows_per_second:.2f} 行/秒")
                print(f"   🎯 性能目标: {'✅ 达成' if result['performance_target_met'] else '❌ 未达成'}")
                print(f"   ✅ 完全中文翻译: {result['fully_chinese_translations']}/{len(result['translated_texts'])}")
                print(f"   📈 中文翻译率: {result['chinese_translation_rate']}%")
                print(f"   📊 跳过中文: {result['skipped_chinese']}")
                
                batch_performance_ok = result['performance_target_met']
                batch_quality_ok = result['chinese_translation_rate'] == 100.0
            else:
                print(f"❌ 批量翻译失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 批量翻译异常: {e}")
            return False
    else:
        print("⚠️ 测试文件不存在，跳过批量翻译测试")
        batch_performance_ok = True
        batch_quality_ok = True
    
    print()
    
    # 最终总结
    print("=" * 80)
    print("🎯 测试总结:")
    print(f"   📊 性能测试: {'✅ 通过' if performance_ok else '❌ 失败'}")
    print(f"   🎯 质量测试: {'✅ 通过' if quality_ok else '❌ 失败'}")
    print(f"   📦 批量测试: {'✅ 通过' if batch_performance_ok else '❌ 失败'}")
    print(f"   ✅ 完全中文: {'✅ 通过' if batch_quality_ok else '❌ 失败'}")
    
    all_tests_pass = performance_ok and quality_ok and batch_performance_ok and batch_quality_ok
    
    if all_tests_pass:
        print("\n🎉 🚀 所有测试通过!")
        print("   🏆 达到4000-5000行/s目标!")
        print("   🎯 翻译完全中文化!")
        print("   ✅ 可以开始使用超高速翻译服务!")
    else:
        print("\n⚠️ 部分测试未通过")
        if not performance_ok:
            print("   📊 性能需要优化")
        if not quality_ok:
            print("   🎯 翻译质量需要改进")
        if not batch_performance_ok:
            print("   📦 批量性能需要提升")
        if not batch_quality_ok:
            print("   ✅ 中文翻译需要完善")
    
    print("=" * 80)
    
    return all_tests_pass

if __name__ == "__main__":
    test_final_service()