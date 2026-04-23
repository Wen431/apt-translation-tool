#!/usr/bin/env python3
"""
NLLB翻译接口综合测试脚本
测试健康检查、单条翻译、批量翻译、中文检测、多语言识别等功能
"""
import requests
import json
import time
from typing import List, Dict

class NLLBInterfaceTester:
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.session = requests.Session()
        
    def test_health_check(self) -> bool:
        """测试健康检查接口"""
        print("\n" + "="*60)
        print("【测试1】健康检查")
        print("="*60)
        
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            print(f"状态码: {response.status_code}")
            print(f"响应内容: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            
            if response.status_code == 200:
                print("✅ 健康检查通过")
                return True
            else:
                print("❌ 健康检查失败")
                return False
        except Exception as e:
            print(f"❌ 连接失败: {e}")
            return False
    
    def test_single_translation(self) -> bool:
        """测试单条翻译"""
        print("\n" + "="*60)
        print("【测试2】单条翻译")
        print("="*60)
        
        test_cases = [
            {
                "name": "英文→中文",
                "text": "Hello, how are you?",
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            },
            {
                "name": "中文→英文",
                "text": "你好，你怎么样？",
                "source_lang": "zho_Hans",
                "target_lang": "eng_Latn"
            },
            {
                "name": "日文→中文",
                "text": "こんにちは、お元気ですか？",
                "source_lang": "jpn_Jpan",
                "target_lang": "zho_Hans"
            },
            {
                "name": "韩文→中文",
                "text": "안녕하세요, 어떻게 지내세요?",
                "source_lang": "kor_Hang",
                "target_lang": "zho_Hans"
            }
        ]
        
        all_passed = True
        
        for case in test_cases:
            print(f"\n测试: {case['name']}")
            print(f"原文: {case['text']}")
            
            payload = {
                "text": case["text"],
                "source_lang": case["source_lang"],
                "target_lang": case["target_lang"]
            }
            
            try:
                start_time = time.time()
                response = self.session.post(f"{self.base_url}/translate", 
                                            json=payload, timeout=10)
                elapsed = time.time() - start_time
                
                if response.status_code == 200:
                    result = response.json()
                    translated_text = result.get("translated_text", result.get("text", ""))
                    print(f"译文: {translated_text}")
                    print(f"耗时: {elapsed:.2f}秒")
                    print("✅ 成功")
                else:
                    print(f"❌ 失败 - 状态码: {response.status_code}")
                    print(f"错误信息: {response.text}")
                    all_passed = False
            except Exception as e:
                print(f"❌ 异常: {e}")
                all_passed = False
        
        return all_passed
    
    def test_batch_translation(self) -> bool:
        """测试批量翻译"""
        print("\n" + "="*60)
        print("【测试3】批量翻译")
        print("="*60)
        
        test_texts = [
            "Good morning",
            "How are you?",
            "Have a nice day",
            "Thank you very much",
            "See you tomorrow"
        ]
        
        print(f"批量翻译 {len(test_texts)} 条英文文本...")
        
        payload = {
            "texts": test_texts,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        
        try:
            start_time = time.time()
            response = self.session.post(f"{self.base_url}/translate/batch",
                                        json=payload, timeout=10)
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                translated_texts = result.get("translated_texts", 
                                              result.get("translations", 
                                                       result.get("results", [])))
                
                print(f"\n翻译结果:")
                for i, (orig, trans) in enumerate(zip(test_texts, translated_texts)):
                    print(f"{i+1}. {orig} → {trans}")
                
                print(f"\n总耗时: {elapsed:.2f}秒")
                print(f"平均耗时: {elapsed/len(test_texts):.2f}秒/条")
                print("✅ 批量翻译成功")
                return True
            else:
                print(f"❌ 失败 - 状态码: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        except Exception as e:
            print(f"❌ 异常: {e}")
            return False
    
    def test_mixed_batch_translation(self) -> bool:
        """测试混合批量翻译"""
        print("\n" + "="*60)
        print("【测试4】混合批量翻译（多语言）")
        print("="*60)
        
        items = [
            {"text": "Hello world", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
            {"text": "Buenos días", "source_lang": "spa_Latn", "target_lang": "zho_Hans"},
            {"text": "Bonjour", "source_lang": "fra_Latn", "target_lang": "zho_Hans"},
            {"text": "Guten Tag", "source_lang": "deu_Latn", "target_lang": "zho_Hans"}
        ]
        
        print(f"混合翻译 {len(items)} 条不同语言文本...")
        
        payload = {"items": items}
        
        try:
            start_time = time.time()
            response = self.session.post(f"{self.base_url}/translate/batch-mixed",
                                        json=payload, timeout=10)
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                translated_texts = result.get("translated_texts", [])
                
                print(f"\n翻译结果:")
                for i, (item, trans) in enumerate(zip(items, translated_texts)):
                    print(f"{i+1}. [{item['source_lang']}] {item['text']} → {trans}")
                
                print(f"\n总耗时: {elapsed:.2f}秒")
                print("✅ 混合批量翻译成功")
                return True
            else:
                print(f"❌ 失败 - 状态码: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        except Exception as e:
            print(f"❌ 异常: {e}")
            return False
    
    def test_chinese_detection(self) -> bool:
        """测试中文检测功能"""
        print("\n" + "="*60)
        print("【测试5】中文检测（应该跳过翻译）")
        print("="*60)
        
        test_cases = [
            {
                "text": "这是一个中文测试",
                "expected_skip": True
            },
            {
                "text": "This is an English test",
                "expected_skip": False
            },
            {
                "text": "混合中文和English text",
                "expected_skip": False
            },
            {
                "text": "こんにちは（包含中文）",
                "expected_skip": False
            }
        ]
        
        all_passed = True
        
        for i, case in enumerate(test_cases, 1):
            print(f"\n测试用例 {i}: {case['text']}")
            print(f"预期行为: {'跳过翻译' if case['expected_skip'] else '进行翻译'}")
            
            payload = {
                "text": case["text"],
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            
            try:
                response = self.session.post(f"{self.base_url}/translate",
                                            json=payload, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    translated_text = result.get("translated_text", 
                                                result.get("text", ""))
                    
                    is_skipped = (translated_text == case["text"])
                    
                    if is_skipped == case["expected_skip"]:
                        print(f"结果: {translated_text}")
                        print("✅ 行为正确")
                    else:
                        print(f"结果: {translated_text}")
                        print("❌ 行为不符合预期")
                        all_passed = False
                else:
                    print(f"❌ 翻译失败 - 状态码: {response.status_code}")
                    all_passed = False
            except Exception as e:
                print(f"❌ 异常: {e}")
                all_passed = False
        
        return all_passed
    
    def test_performance(self, batch_size: int = 10) -> bool:
        """性能测试"""
        print("\n" + "="*60)
        print("【测试6】性能测试")
        print("="*60)
        
        test_texts = [f"Test sentence number {i+1} for performance testing." 
                     for i in range(batch_size)]
        
        print(f"测试批量大小: {batch_size}")
        print(f"测试文本数量: {len(test_texts)}")
        
        # 测试单条翻译性能
        print("\n--- 单条翻译性能 ---")
        single_times = []
        for i, text in enumerate(test_texts[:5], 1):
            payload = {
                "text": text,
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            try:
                start = time.time()
                response = self.session.post(f"{self.base_url}/translate",
                                            json=payload, timeout=10)
                elapsed = time.time() - start
                single_times.append(elapsed)
                print(f"  第{i}条: {elapsed:.2f}秒")
            except Exception as e:
                print(f"  第{i}条: 失败 - {e}")
        
        if single_times:
            avg_single = sum(single_times) / len(single_times)
            print(f"  平均: {avg_single:.2f}秒/条")
            print(f"  吞吐量: {1/avg_single:.2f}条/秒")
        
        # 测试批量翻译性能
        print(f"\n--- 批量翻译性能 (批量大小={batch_size}) ---")
        payload = {
            "texts": test_texts,
            "source_lang": "eng_Latn",
            "target_lang": "zho_Hans"
        }
        
        try:
            start = time.time()
            response = self.session.post(f"{self.base_url}/translate/batch",
                                        json=payload, timeout=10)
            elapsed = time.time() - start
            
            if response.status_code == 200:
                avg_batch = elapsed / len(test_texts)
                print(f"  总耗时: {elapsed:.2f}秒")
                print(f"  平均: {avg_batch:.2f}秒/条")
                print(f"  吞吐量: {len(test_texts)/elapsed:.2f}条/秒")
                print("✅ 性能测试完成")
                return True
            else:
                print(f"❌ 批量翻译失败")
                return False
        except Exception as e:
            print(f"❌ 异常: {e}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*60)
        print("🚀 开始NLLB翻译接口综合测试")
        print("="*60)
        print(f"接口地址: {self.base_url}")
        
        results = {}
        
        # 运行各项测试
        results["健康检查"] = self.test_health_check()
        results["单条翻译"] = self.test_single_translation()
        results["批量翻译"] = self.test_batch_translation()
        results["混合批量翻译"] = self.test_mixed_batch_translation()
        results["中文检测"] = self.test_chinese_detection()
        results["性能测试"] = self.test_performance()
        
        # 输出总结
        print("\n" + "="*60)
        print("📊 测试总结")
        print("="*60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for test_name, passed_flag in results.items():
            status = "✅ 通过" if passed_flag else "❌ 失败"
            print(f"{test_name:.<30} {status}")
        
        print("-"*60)
        print(f"总计: {passed}/{total} 测试通过")
        
        if passed == total:
            print("🎉 所有测试通过!")
        else:
            print("⚠️  部分测试失败，请检查")
        
        print("="*60)
        
        return passed == total

def main():
    import sys
    
    # 支持命令行参数指定接口地址
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8001"
    
    tester = NLLBInterfaceTester(base_url)
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
