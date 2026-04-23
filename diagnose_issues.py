#!/usr/bin/env python3
"""
诊断预览和输出目录问题
"""
import requests
import time
import os
import csv

BASE_URL = "http://localhost:3000"

def diagnose():
    print("=" * 70)
    print("🔍 问题诊断")
    print("=" * 70)
    
    # 1. 诊断预览响应速度
    print("\n【问题1】预览响应速度诊断")
    print("-" * 70)
    
    test_files = ["test_new_english.csv", "test_small.csv"]
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"⚠️  文件不存在: {test_file}")
            continue
            
        print(f"\n测试文件: {test_file}")
        file_size = os.path.getsize(test_file)
        print(f"文件大小: {file_size / 1024:.2f} KB")
        
        try:
            # 测试预览API
            start = time.time()
            response = requests.get(
                f"{BASE_URL}/api/preview",
                params={"file_path": test_file, "preview_rows": 10},
                timeout=30
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                rows = data.get('preview_rows', 0)
                total = data.get('total_rows', 0)
                
                print(f"✅ 预览成功")
                print(f"   响应时间: {elapsed:.3f}秒")
                print(f"   预览行数: {rows}")
                print(f"   总行数: {total}")
                
                if elapsed > 5:
                    print(f"   ⚠️  响应慢（>{elapsed:.1f}秒）")
                else:
                    print(f"   ✅ 响应正常")
            else:
                print(f"❌ 预览失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 预览异常: {e}")
    
    # 2. 诊断输出目录
    print("\n【问题2】输出目录诊断")
    print("-" * 70)
    
    output_dirs = [
        "translation_results",
        "step3_translated",
        "output"
    ]
    
    print("检查输出目录:")
    for dir_name in output_dirs:
        if os.path.exists(dir_name):
            files = os.listdir(dir_name)
            csv_files = [f for f in files if f.endswith('.csv')]
            print(f"✅ {dir_name}: {len(csv_files)} 个CSV文件")
            if csv_files:
                for f in csv_files[:3]:
                    print(f"   - {f}")
        else:
            print(f"⚠️  {dir_name}: 不存在")
    
    # 3. 测试管线状态API
    print("\n【问题3】管线状态诊断")
    print("-" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 管线状态API正常")
            print(f"   运行状态: {data.get('is_running')}")
            print(f"   进度: {data.get('progress', 0)}%")
            print(f"   输出目录: {data.get('last_output_dir', data.get('output_dir', 'None'))}")
        else:
            print(f"❌ 管线状态API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 管线状态API异常: {e}")
    
    # 4. 测试open_folder API
    print("\n【问题4】打开文件夹诊断")
    print("-" * 70)
    
    try:
        response = requests.post(f"{BASE_URL}/api/open_folder", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 打开文件夹API正常")
            print(f"   返回路径: {data.get('output_dir', data.get('path', 'None'))}")
        else:
            print(f"❌ 打开文件夹API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 打开文件夹API异常: {e}")
    
    # 5. 检查translation_results目录
    print("\n【问题5】translation_results目录详细检查")
    print("-" * 70)
    
    output_dir = "translation_results"
    if os.path.exists(output_dir):
        print(f"✅ 目录存在: {os.path.abspath(output_dir)}")
        
        files = []
        for root, dirs, filenames in os.walk(output_dir):
            for f in filenames:
                if f.endswith('.csv'):
                    filepath = os.path.join(root, f)
                    size = os.path.getsize(filepath)
                    files.append((f, size))
        
        if files:
            print(f"   找到 {len(files)} 个CSV文件:")
            for f, size in files[:5]:
                print(f"   - {f} ({size/1024:.2f} KB)")
            if len(files) > 5:
                print(f"   ... 还有 {len(files) - 5} 个文件")
        else:
            print(f"⚠️  目录为空")
    else:
        print(f"⚠️  目录不存在，需要创建")
        try:
            os.makedirs(output_dir, exist_ok=True)
            print(f"✅ 已创建目录")
        except Exception as e:
            print(f"❌ 创建目录失败: {e}")
    
    print("\n" + "=" * 70)
    print("📋 诊断总结")
    print("=" * 70)
    print("可能的问题原因:")
    print("1. 预览响应慢: 总行数计算可能很慢")
    print("2. 输出目录: translation_results目录可能为空")
    print("3. 管线状态: 检查是否正确运行")
    print("\n💡 建议:")
    print("1. 刷新浏览器页面")
    print("2. 选择'全部翻译'模式")
    print("3. 启动任务管线")
    print("4. 检查translation_results目录")
    print("=" * 70)

if __name__ == "__main__":
    diagnose()