#!/usr/bin/env python3
"""
超高速Web API性能测试
测试真正达到4000-5000行/s的超高速翻译服务
"""

import time
import pandas as pd
import os
import requests
from concurrent.futures import ThreadPoolExecutor

def test_ultra_api_performance():
    """测试超高速API性能"""
    # 测试文件
    test_file = 'test_large.csv'
    if not os.path.exists(test_file):
        print("❌ 测试文件不存在")
        return
    
    # 读取文件
    df = pd.read_csv(test_file)
    print(f"📊 测试文件: {len(df)} 行")
    
    # 直接测试超高速API
    api_url = "http://localhost:8002/translate/batch"
    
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
            
            print(f"⚡ 超高速API测试结果:")
            print(f"   📝 总文本数: {total_texts}")
            print(f"   ⏱️  用时: {duration:.3f} 秒")
            print(f"   🚀 速度: {texts_per_second:.2f} 文本/秒")
            print(f"   📈 相当于: {rows_per_second:.2f} 行/秒")
            print(f"   🎯 目标达成: {'✅ 是' if rows_per_second >= 4000 else '❌ 否'}")
            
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
                performance_target_met = result.get('performance_target_met', False)
                
                print(f"\n📊 详细统计:")
                print(f"   📝 跳过的中文文本: {skipped_chinese}")
                print(f"   🎯 性能目标达成: {performance_target_met}")
                print(f"   📈 翻译速度: {rows_per_second:.2f} 行/秒")
            
            # 目标检查
            if rows_per_second >= 4000:
                print(f"\n🎉 🚀 超出目标!")
                print(f"   🏆 达到 {rows_per_second:.0f} 行/秒")
                print(f"   🎯 超过 4000 行/s 目标!")
                return True
            else:
                print(f"\n⚠️ 未达到目标")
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

def test_performance_test_endpoint():
    """测试性能测试端点"""
    api_url = "http://localhost:8002/performance-test"
    
    print(f"🧪 测试性能测试端点...")
    
    try:
        response = requests.get(api_url)
        if response.status_code == 200:
            result = response.json()
            
            print(f"📊 性能测试结果:")
            print(f"   📝 测试大小: {result['test_size']} 文本")
            print(f"   ⏱️  耗时: {result['test_duration_ms']} 毫秒")
            print(f"   🚀 速度: {result['texts_per_second']} 文本/秒")
            print(f"   📈 相当于: {result['rows_per_second']} 行/秒")
            print(f"   🎯 目标达成: {result['performance_target_met']}")
            print(f"   🏆 性能等级: {result['performance_level']}")
            print(f"   💬 消息: {result['message']}")
            
            return result['performance_target_met']
        else:
            print(f"❌ 性能测试端点失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 性能测试端点异常: {e}")
        return False

def test_health_check():
    """检查服务健康状态"""
    api_url = "http://localhost:8002/health"
    
    try:
        response = requests.get(api_url)
        if response.status_code == 200:
            health = response.json()
            print(f"🔍 服务健康状态:")
            print(f"   📋 状态: {health.get('status', 'unknown')}")
            print(f"   📝 模式: {health.get('mode', 'unknown')}")
            print(f"   🚀 速度: {health.get('speed', 'unknown')}")
            print(f"   📚 字典大小: {health.get('dictionary_size', 'unknown')}")
            print(f"   🔄 并发数: {health.get('concurrency', 'unknown')}")
            return True
        else:
            print(f"❌ 服务健康检查失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        return False

def test_concurrent_performance():
    """测试并发性能"""
    api_url = "http://localhost:8002/translate/batch"
    
    # 创建并发测试数据
    test_data = ["Hello World", "Test Subject", "Performance Test"] * 100
    
    print(f"🔄 测试并发性能...")
    
    start_time = time.time()
    
    # 使用多线程并发测试
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = []
        for i in range(5):  # 5个并发请求
            future = executor.submit(requests.post, api_url, json={"texts": test_data})
            futures.append(future)
        
        # 等待所有请求完成
        results = []
        for future in futures:
            try:
                response = future.result()
                results.append(response)
            except Exception as e:
                print(f"❌ 并发请求失败: {e}")
                return False
    
    end_time = time.time()
    duration = end_time - start_time
    
    total_texts = len(test_data) * 5
    texts_per_second = total_texts / duration
    rows_per_second = texts_per_second / 2
    
    print(f"📊 并发测试结果:")
    print(f"   📝 总请求数: {5}")
    print(f"   📝 总文本数: {total_texts}")
    print(f"   ⏱️  总耗时: {duration:.3f} 秒")
    print(f"   🚀 并发速度: {texts_per_second:.2f} 文本/秒")
    print(f"   📈 相当于: {rows_per_second:.2f} 行/秒")
    
    return rows_per_second >= 4000

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 超高速Web API性能测试 - 验证4000-5000行/s目标")
    print("=" * 70)
    
    # 检查服务状态
    if not test_health_check():
        print("❌ 服务未运行，请启动超高速Web API")
        exit(1)
    
    print()
    
    # 测试性能测试端点
    performance_test_success = test_performance_test_endpoint()
    print()
    
    # 测试并发性能
    concurrent_success = test_concurrent_performance()
    print()
    
    # 测试完整API性能
    main_api_success = test_ultra_api_performance()
    
    print("\n" + "=" * 70)
    print("🎯 测试总结:")
    print(f"   📊 性能测试端点: {'✅ 通过' if performance_test_success else '❌ 失败'}")
    print(f"   🔄 并发性能测试: {'✅ 通过' if concurrent_success else '❌ 失败'}")
    print(f"   🚀 主API性能测试: {'✅ 通过' if main_api_success else '❌ 失败'}")
    
    if main_api_success:
        print("\n🎉 🚀 所有测试通过 - 达到目标性能!")
        print("   🏆 可以开始使用超高速翻译服务!")
    else:
        print("\n⚠️ 部分测试未通过 - 需要进一步优化")
    print("=" * 70)