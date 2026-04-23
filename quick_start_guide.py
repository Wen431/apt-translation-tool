#!/usr/bin/env python3
"""
快速开始指南 - 使用小文件测试翻译系统
"""
import requests
import time
import os
import csv

BASE_URL = "http://localhost:3000"

def quick_start():
    print("=" * 70)
    print("🚀 NLLB翻译系统 - 快速开始指南")
    print("=" * 70)
    
    # 1. 检查服务状态
    print("\n【1】检查服务状态")
    print("-" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Web服务运行正常")
        else:
            print("❌ Web服务异常")
    except:
        print("❌ Web服务未启动")
        return
    
    # 2. 测试翻译功能（小文件）
    print("\n【2】测试翻译功能")
    print("-" * 70)
    
    test_texts = [
        "Hello world",
        "Good morning",
        "Thank you very much"
    ]
    
    for text in test_texts:
        try:
            response = requests.post(
                f"{BASE_URL}/translate",
                json={"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"✅ {text:20} -> {translated}")
            else:
                print(f"❌ {text}")
        except Exception as e:
            print(f"❌ {text}: {e}")
    
    # 3. 查找小文件
    print("\n【3】查找小文件进行测试")
    print("-" * 70)
    
    csv_files = []
    for file in os.listdir('.'):
        if file.endswith('.csv'):
            size = os.path.getsize(file)
            if size < 100000:  # < 100KB
                csv_files.append((file, size))
    
    csv_files.sort(key=lambda x: x[1])
    
    print(f"找到 {len(csv_files)} 个小文件 (<100KB):")
    for file, size in csv_files[:5]:
        print(f"   - {file} ({size/1024:.1f} KB)")
    
    if csv_files:
        test_file = csv_files[0][0]
        print(f"\n使用文件测试预览: {test_file}")
        
        try:
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": test_file, "preview_rows": 5},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 预览成功")
                print(f"   行数: {data.get('preview_rows', 0)}")
                print(f"   列: {', '.join(data.get('columns', [])[:5])}")
            else:
                print(f"❌ 预览失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 预览异常: {e}")
    
    # 4. 测试输出目录
    print("\n【4】输出目录")
    print("-" * 70)
    
    output_dir = os.path.abspath("translation_results")
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"✅ 输出目录: {output_dir}")
    files = [f for f in os.listdir(output_dir) if f.endswith('.csv')]
    print(f"   已翻译文件数: {len(files)}")
    
    # 5. 使用说明
    print("\n" + "=" * 70)
    print("📝 使用说明")
    print("=" * 70)
    print("1. 打开浏览器: http://localhost:3000")
    print("2. 选择小文件进行预览（避免大文件预览失败）")
    print("3. 选择字段（subject, content等）")
    print("4. ⚠️ 重要：翻译模式选择'全部翻译'")
    print("5. 点击'启动任务管线'")
    print("6. 等待完成，查看translation_results目录")
    print("\n💡 提示:")
    print("   - 使用小文件测试（<100KB）")
    print("   - 大文件预览可能会失败（字段限制）")
    print("   - 但翻译功能正常，只是预览慢")
    print("=" * 70)

if __name__ == "__main__":
    quick_start()