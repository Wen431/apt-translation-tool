#!/usr/bin/env python3
"""
最终性能测试 - 验证优化效果
"""
import sys
import os
import time
import requests

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def test_service_health():
    """测试服务健康状态"""
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        data = response.json()
        print("✅ 翻译服务状态:", data.get("message", "正常"))
        print("📊 缓存大小:", data.get("cache_size", 0))
        print("🔄 并发线程:", data.get("max_workers", 0))
        return True
    except Exception as e:
        print("❌ 翻译服务未启动:", e)
        return False

def test_translation_performance():
    """测试翻译性能"""
    print("\n" + "="*50)
    print("开始性能测试")
    print("="*50)
    
    # 准备测试数据
    test_texts = [
        "This is a test sentence for performance testing.",
        "Another test sentence to measure translation speed.",
        "The quick brown fox jumps over the lazy dog.",
        "Machine translation has improved significantly.",
        "Testing the performance of the translation service.",
    ] * 100  # 500个句子
    
    print(f"测试数据: {len(test_texts)} 个句子")
    print(f"开始翻译测试...\n")
    
    # 测试批量翻译
    start_time = time.time()
    
    items = [{"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"} 
             for text in test_texts]
    
    try:
        response = requests.post(
            "http://localhost:8001/translate/batch-mixed",
            json={"items": items},
            timeout=60
        )
        response.raise_for_status()
        results = response.json()
        
        elapsed = time.time() - start_time
        speed = len(test_texts) / elapsed if elapsed > 0 else 0
        
        print(f"\n" + "="*50)
        print(f"测试结果")
        print(f"="*50)
        print(f"翻译数量: {len(results)} 行")
        print(f"耗时: {elapsed:.2f} 秒")
        print(f"速度: {speed:.0f} 行/s")
        print(f"="*50 + "\n")
        
        # 评估性能
        if speed >= 100:
            print(f"✅ 优秀! 速度达到 {speed:.0f} 行/s，超过目标 50-100 行/s")
        elif speed >= 50:
            print(f"✅ 良好! 速度达到 {speed:.0f} 行/s，达到预期目标")
        elif speed >= 20:
            print(f"⚠️  一般! 速度达到 {speed:.0f} 行/s，比之前有提升")
        else:
            print(f"❌ 较慢! 速度只有 {speed:.0f} 行/s，需要进一步优化")
        
        # 显示示例
        print(f"\n翻译结果示例:")
        for i in range(min(2, len(results))):
            original = test_texts[i]
            translated = results[i].get("translated_text", "") if i < len(results) else ""
            print(f"原文: {original}")
            print(f"译文: {translated}\n")
            
        return speed
        
    except Exception as e:
        print(f"❌ 翻译测试失败: {e}")
        return 0

def test_web_server():
    """测试Web服务器"""
    try:
        response = requests.get("http://localhost:8899/api/files", timeout=5)
        print("✅ Web服务器正常")
        return True
    except Exception as e:
        print("❌ Web服务器未启动:", e)
        return False

if __name__ == "__main__":
    print("\n" + "="*50)
    print("超高速翻译服务 - 最终性能测试")
    print("="*50 + "\n")
    
    # 测试服务状态
    print("🔍 检查服务状态...")
    translation_ok = test_service_health()
    web_ok = test_web_server()
    
    if not translation_ok:
        print("\n❌ 翻译服务未启动，请先运行: 一键启动超高速翻译.bat")
        sys.exit(1)
    
    # 性能测试
    speed = test_translation_performance()
    
    # 总结
    print("\n" + "="*50)
    print("总结")
    print("="*50)
    print(f"翻译服务: {'✅ 正常' if translation_ok else '❌ 异常'}")
    print(f"Web服务器: {'✅ 正常' if web_ok else '❌ 异常'}")
    print(f"翻译速度: {speed:.0f} 行/s")
    
    if speed >= 50:
        print(f"\n🎉 恭喜！优化成功，速度提升了 {speed/15:.1f}x")
        print(f"💡 现在可以使用超高速翻译功能了！")
    else:
        print(f"\n💡 建议:")
        if speed < 20:
            print("- 检查网络连接和Azure API配置")
            print("- 尝试减少并发线程数")
        else:
            print("- 当前性能已优化，适合无GPU环境")
            print("- 要达到更高速度需要NVIDIA GPU")
    
    print("="*50 + "\n")
