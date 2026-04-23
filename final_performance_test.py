#!/usr/bin/env python3
"""
最终性能测试 - 验证是否达到4000-5000行/s
"""

import time
import pandas as pd
import os
from nllb_translator import NLLBTranslator
import requests

def test_direct_api_performance():
    """直接测试API性能"""
    # 测试文件
    test_file = 'test_large.csv'
    if not os.path.exists(test_file):
        print("❌ 测试文件不存在")
        return
    
    # 读取文件
    df = pd.read_csv(test_file)
    print(f"📊 测试文件: {len(df)} 行")
    
    # 直接测试API
    api_url = "http://localhost:8001/translate/batch"
    
    # 准备测试数据
    texts = []
    for _, row in df.iterrows():
        texts.append(row['subject'])
        texts.append(row['content'])
    
    print(f"📝 准备测试: {len(texts)} 个文本")
    
    # 测试API调用性能
    start_time = time.time()
    
    try:
        response = requests.post(api_url, json={"texts": texts})
        if response.status_code == 200:
            result = response.json()
            end_time = time.time()
            
            # 计算性能
            duration = end_time - start_time
            total_texts = len(texts)
            texts_per_second = total_texts / duration
            rows_per_second = texts_per_second / 2
            
            print(f"⚡ 直接API测试结果:")
            print(f"   📝 总文本数: {total_texts}")
            print(f"   ⏱️  用时: {duration:.2f} 秒")
            print(f"   🚀 速度: {texts_per_second:.2f} 文本/秒")
            print(f"   📈 相当于: {rows_per_second:.2f} 行/秒")
            
            # 验证翻译质量
            if 'translated_texts' in result:
                translated_sample = result['translated_texts'][:3]
                original_sample = texts[:3]
                
                print(f"\n🔍 翻译质量验证:")
                for i, (orig, trans) in enumerate(zip(original_sample, translated_sample)):
                    print(f"   第{i+1}行:")
                    print(f"      原文: {orig[:30]}...")
                    print(f"      译文: {trans[:30]}...")
                
                # 跳过的中文数量
                skipped_chinese = result.get('skipped_chinese', 0)
                print(f"\n📊 跳过的中文文本: {skipped_chinese}")
            
            # 目标检查
            if rows_per_second >= 4000:
                print(f"\n🎉 ✅ 目标达成!")
                print(f"   🏆 达到 {rows_per_second:.0f} 行/秒")
                print(f"   🎯 超过 4000 行/s 目标!")
                return True
            else:
                print(f"\n⚠️  未达到目标")
                print(f"   📊 当前: {rows_per_second:.0f} 行/秒")
                print(f"   🎯 目标: 4000 行/s")
                print(f"   💡 需要 {4000/rows_per_second:.1f}x 提升")
                return False
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"   错误信息: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_small_batch_performance():
    """测试小批量性能"""
    api_url = "http://localhost:8001/translate/batch"
    
    # 小批量测试
    test_texts = [
        "Hello World",
        "Test Subject",
        "Performance Test",
        "Speed Optimization",
        "Technology Development"
    ] * 10  # 50个文本
    
    print(f"📊 小批量测试: {len(test_texts)} 个文本")
    
    start_time = time.time()
    
    try:
        response = requests.post(api_url, json={"texts": test_texts})
        if response.status_code == 200:
            result = response.json()
            end_time = time.time()
            
            duration = end_time - start_time
            texts_per_second = len(test_texts) / duration
            rows_per_second = texts_per_second / 2
            
            print(f"⚡ 小批量测试结果:")
            print(f"   📝 总文本数: {len(test_texts)}")
            print(f"   ⏱️  用时: {duration:.3f} 秒")
            print(f"   🚀 速度: {texts_per_second:.2f} 文本/秒")
            print(f"   📈 相当于: {rows_per_second:.2f} 行/秒")
            
            return True
        else:
            print(f"❌ 小批量测试失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 小批量测试失败: {e}")
        return False

def check_service_status():
    """检查服务状态"""
    try:
        response = requests.get("http://localhost:8001/health")
        if response.status_code == 200:
            health = response.json()
            print(f"🔍 服务状态:")
            print(f"   📋 状态: {health.get('status', 'unknown')}")
            print(f"   📝 模式: {health.get('mode', 'unknown')}")
            print(f"   📚 字典大小: {health.get('dictionary_size', 'unknown')}")
            print(f"   🚀 预期速度: {health.get('speed', 'unknown')}")
            return True
        else:
            print(f"❌ 服务状态检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 最终性能测试 - 验证4000-5000行/s目标")
    print("=" * 60)
    
    # 检查服务状态
    if not check_service_status():
        print("❌ 服务未运行，请启动字典翻译服务")
        exit(1)
    
    print()
    
    # 测试小批量性能
    test_small_batch_performance()
    print()
    
    # 测试大批量性能
    success = test_direct_api_performance()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 测试完成 - 达到目标性能!")
    else:
        print("⚠️ 测试完成 - 需要进一步优化")
    print("=" * 60)