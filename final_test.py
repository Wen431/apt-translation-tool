#!/usr/bin/env python3
"""
最终测试 - 验证预览和翻译功能
"""
import requests
import time
import os

BASE_URL = "http://localhost:3000"

def final_test():
    print("=" * 70)
    print("🔍 最终测试")
    print("=" * 70)
    
    # 1. 测试预览功能
    print("\n【1】预览功能测试")
    print("-" * 70)
    
    test_files = [
        "test_new_english.csv",
        "test_small.csv"
    ]
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"⚠️  文件不存在: {test_file}")
            continue
        
        print(f"\n测试: {test_file}")
        
        try:
            start = time.time()
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": test_file, "preview_rows": 5},
                timeout=10
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 预览成功")
                print(f"   响应时间: {elapsed:.3f}秒")
                print(f"   预览行数: {data.get('preview_rows', 0)}")
                print(f"   总行数: {data.get('total_rows', 0)}")
            else:
                print(f"❌ 预览失败: {response.status_code}")
                print(f"   错误: {response.text}")
        except Exception as e:
            print(f"❌ 预览异常: {e}")
    
    # 2. 测试中文文件名预览
    print("\n【2】中文文件名测试")
    print("-" * 70)
    
    chinese_files = [f for f in os.listdir('.') if f.endswith('.csv') and any('\u4e00' <= c <= '\u9fff' for c in f)]
    
    if chinese_files:
        test_file = chinese_files[0]
        print(f"\n测试: {test_file}")
        
        try:
            import urllib.parse
            encoded_path = urllib.parse.quote(test_file)
            
            start = time.time()
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": encoded_path, "preview_rows": 5},
                timeout=10
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 中文文件名预览成功")
                print(f"   响应时间: {elapsed:.3f}秒")
                print(f"   预览行数: {data.get('preview_rows', 0)}")
            else:
                print(f"❌ 中文文件名预览失败: {response.status_code}")
                print(f"   错误: {response.text[:200]}")
        except Exception as e:
            print(f"❌ 中文文件名预览异常: {e}")
    else:
        print(f"⚠️  没有找到中文文件名的CSV文件")
    
    # 3. 测试翻译功能
    print("\n【3】翻译功能测试")
    print("-" * 70)
    
    test_texts = [
        "Hello world",
        "Good morning",
        "Thank you"
    ]
    
    success = 0
    for text in test_texts:
        try:
            payload = {
                "text": text,
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            
            response = requests.post(
                f"{BASE_URL}/translate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"✅ {text:20} -> {translated:20}")
                success += 1
            else:
                print(f"❌ {text} - {response.status_code}")
        except Exception as e:
            print(f"❌ {text} - {e}")
    
    print(f"\n翻译测试: {success}/{len(test_texts)} 成功")
    
    # 4. 测试输出目录
    print("\n【4】输出目录测试")
    print("-" * 70)
    
    try:
        response = requests.post(f"{BASE_URL}/api/open_folder", timeout=5)
        if response.status_code == 200:
            data = response.json()
            output_dir = data.get('output_dir', data.get('path', 'None'))
            print(f"✅ 打开文件夹API正常")
            print(f"   输出目录: {output_dir}")
            
            if os.path.exists(output_dir):
                files = [f for f in os.listdir(output_dir) if f.endswith('.csv')]
                print(f"   CSV文件数: {len(files)}")
        else:
            print(f"❌ API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ API异常: {e}")
    
    print("\n" + "=" * 70)
    print("✅ 最终测试完成")
    print("=" * 70)
    print("\n💡 现在可以:")
    print("   1. 刷新浏览器页面")
    print("   2. 预览CSV文件")
    print("   3. 选择'全部翻译'模式")
    print("   4. 启动翻译任务")
    print("=" * 70)

if __name__ == "__main__":
    final_test()