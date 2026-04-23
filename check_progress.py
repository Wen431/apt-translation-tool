#!/usr/bin/env python3
"""
检查进度条功能
"""
import requests
import time

BASE_URL = "http://localhost:3000"

def check_progress():
    print("=" * 70)
    print("🔍 检查进度条功能")
    print("=" * 70)
    
    # 检查状态
    print("\n【1】检查当前状态")
    print("-" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 状态API正常")
            print(f"   运行中: {data.get('is_running')}")
            print(f"   进度: {data.get('progress', 0)}%")
            print(f"   输出目录: {data.get('output_dir', 'None')}")
            print(f"   最新日志:")
            logs = data.get('logs', [])
            for log in logs[-5:]:
                print(f"     - {log.get('message', '')}")
        else:
            print(f"❌ 状态API失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 异常: {e}")
    
    # 启动一个测试翻译任务
    print("\n【2】启动测试翻译任务")
    print("-" * 70)
    
    try:
        payload = {
            "columns": ["subject"],
            "trim_length": 325,
            "translate_mode": "新建列(_zh)",
            "backend": "nllb",
            "use_cluster": False,
            "use_long_sender": False,
            "use_rules": False,
            "do_split": False,
            "file_paths": ["test_small.csv"]
        }
        
        response = requests.post(f"{BASE_URL}/api/run", json=payload, timeout=10)
        print(f"启动状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {result}")
        else:
            print(f"失败: {response.text}")
    except Exception as e:
        print(f"❌ 启动异常: {e}")
    
    # 实时监控进度
    print("\n【3】实时监控进度（每2秒检查一次）")
    print("-" * 70)
    
    for i in range(10):
        time.sleep(2)
        
        try:
            response = requests.get(f"{BASE_URL}/api/status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                is_running = data.get('is_running')
                progress = data.get('progress', 0)
                logs = data.get('logs', [])
                
                # 显示进度条
                bar_len = 30
                filled = int(bar_len * progress / 100)
                bar = "█" * filled + "░" * (bar_len - filled)
                
                print(f"\r[{i*2}s] |{bar}| {progress}%", end="", flush=True)
                
                # 如果有日志，显示最新一条
                if logs:
                    latest_log = logs[-1].get('message', '')
                    print(f"\n   {latest_log}")
                
                # 如果任务完成，退出
                if not is_running and progress == 100:
                    print("\n\n✅ 翻译任务完成!")
                    break
            else:
                print(f"\n❌ 状态查询失败: {response.status_code}")
                break
        except Exception as e:
            print(f"\n❌ 监控异常: {e}")
            break
    
    # 检查输出文件
    print("\n【4】检查输出文件")
    print("-" * 70)
    
    import os
    output_dir = "translation_results"
    if os.path.exists(output_dir):
        files = [f for f in os.listdir(output_dir) if f.endswith('.csv')]
        print(f"输出目录: {output_dir}")
        print(f"文件数量: {len(files)}")
        for f in files[-3:]:
            print(f"  - {f}")
    else:
        print(f"⚠️  输出目录不存在")
    
    print("\n" + "=" * 70)
    print("✅ 检查完成")
    print("=" * 70)

if __name__ == "__main__":
    check_progress()