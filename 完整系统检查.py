"""
完整系统检查工具
检查NLLB翻译系统的所有功能
"""

import os
import sys
import time
import subprocess
from pathlib import Path

def print_header(title):
    """打印标题"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def check_1_service():
    """检查1: NLLB翻译服务"""
    print_header("检查1: NLLB翻译服务")
    
    print("[1.1] 检查服务是否运行...")
    
    try:
        import requests
        response = requests.get('http://localhost:8001/health', timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ 服务运行中!")
            print(f"     状态: {data.get('message', 'OK')}")
            print(f"     缓存大小: {data.get('cache_size', 0)} 条")
            print(f"     优化特性: {data.get('optimization', 'N/A')}")
            
            service_ok = True
        else:
            print(f"  ❌ 服务响应异常: {response.status_code}")
            service_ok = False
            
    except Exception as e:
        print(f"  ❌ 服务未运行: {e}")
        service_ok = False
    
    print("\n[1.2] 测试翻译功能...")
    
    if service_ok:
        try:
            test_text = "Hello, how are you?"
            response = requests.post(
                'http://localhost:8001/translate',
                json={
                    'text': test_text,
                    'source_lang': 'eng_Latn',
                    'target_lang': 'zho_Hans'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                translated = result.get('translated_text', '')
                print(f"  ✅ 翻译功能正常")
                print(f"     原文: {test_text}")
                print(f"     译文: {translated}")
            else:
                print(f"  ❌ 翻译失败: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ 翻译测试失败: {e}")
    else:
        print("  ⚠️  跳过（服务未运行）")
    
    return service_ok

def check_2_performance():
    """检查2: 翻译性能"""
    print_header("检查2: 翻译性能测试")
    
    try:
        import requests
        
        print("[2.1] 测试单条翻译...")
        test_text = "Good morning, how are you today?"
        
        start = time.time()
        response = requests.post(
            'http://localhost:8001/translate',
            json={
                'text': test_text,
                'source_lang': 'eng_Latn',
                'target_lang': 'zho_Hans'
            },
            timeout=10
        )
        elapsed_single = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            translated = result.get('translated_text', '')
            print(f"  ✅ 单条翻译成功")
            print(f"     耗时: {elapsed_single:.3f}s")
            print(f"     译文: {translated}")
        else:
            print(f"  ❌ 单条翻译失败")
            elapsed_single = 999
        
        print("\n[2.2] 测试批量翻译...")
        batch_sizes = [10, 50]
        
        for size in batch_sizes:
            texts = [f"Test message number {i+1}" for i in range(size)]
            
            start = time.time()
            response = requests.post(
                'http://localhost:8001/translate/batch',
                json={
                    'texts': texts,
                    'source_lang': 'eng_Latn',
                    'target_lang': 'zho_Hans'
                },
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                speed = size / elapsed if elapsed > 0 else 0
                print(f"  ✅ 批量{size}条: {elapsed:.2f}s ({speed:.1f}条/秒)")
            else:
                print(f"  ❌ 批量{size}条失败")
        
        print("\n[2.3] 性能评估...")
        if elapsed_single < 3:
            print(f"  ⭐ 单条速度: 良好 ({elapsed_single:.3f}s)")
        elif elapsed_single < 10:
            print(f"  ⚠️  单条速度: 一般 ({elapsed_single:.3f}s)")
        else:
            print(f"  ❌ 单条速度: 较慢 ({elapsed_single:.3f}s)")
        
        # 估算100万行时间
        estimated_time = (1000000 / 5) / 3600  # 假设5条/秒
        print(f"\n  📊 100万行估算时间: {estimated_time:.1f}小时")
        
        return elapsed_single < 10
        
    except Exception as e:
        print(f"  ❌ 性能测试失败: {e}")
        return False

def check_3_output():
    """检查3: 翻译结果输出"""
    print_header("检查3: 翻译结果输出")
    
    print("[3.1] 检查输出目录...")
    
    output_dir = "translation_results"
    
    if os.path.exists(output_dir):
        print(f"  ✅ 输出目录存在: {output_dir}")
        
        files = [f for f in os.listdir(output_dir) if f.endswith('.csv')]
        
        if files:
            print(f"  ✅ 找到 {len(files)} 个CSV文件:\n")
            
            for f in files:
                path = os.path.join(output_dir, f)
                size = os.path.getsize(path)
                
                if size > 1024*1024*1024:  # GB
                    size_str = f"{size/(1024**3):.2f} GB"
                elif size > 1024*1024:  # MB
                    size_str = f"{size/(1024**2):.2f} MB"
                else:
                    size_str = f"{size/1024:.2f} KB"
                
                print(f"     📄 {f}")
                print(f"        大小: {size_str}")
                print()
        else:
            print(f"  ⚠️  目录为空")
            files = []
    else:
        print(f"  ❌ 输出目录不存在: {output_dir}")
        files = []
    
    print("[3.2] 检查翻译结果内容...")
    
    if files:
        # 检查第一个文件
        main_file = files[0] if files else None
        
        if main_file:
            path = os.path.join(output_dir, main_file)
            
            try:
                import pandas as pd
                
                # 读取前100行
                df = pd.read_csv(path, nrows=100, encoding='utf-8')
                
                print(f"  ✅ 文件可读取")
                print(f"     预览行数: {len(df)}")
                print(f"     列数: {len(df.columns)}")
                
                # 检查列名
                print(f"\n  列名:")
                for i, col in enumerate(df.columns[:10], 1):
                    print(f"     {i}. {col}")
                
                if len(df.columns) > 10:
                    print(f"     ... 共 {len(df.columns)} 列")
                
                # 检查翻译质量
                print(f"\n[3.3] 翻译质量检查...")
                
                if 'subject' in df.columns:
                    chinese_count = df['subject'].str.contains('[\u4e00-\u9fff]', na=False).sum()
                    ratio = chinese_count / len(df) * 100
                    print(f"  ✅ subject列: {chinese_count}/{len(df)} ({ratio:.1f}%) 包含中文")
                
                if 'content' in df.columns:
                    chinese_count = df['content'].str.contains('[\u4e00-\u9fff]', na=False).sum()
                    ratio = chinese_count / len(df) * 100
                    print(f"  ✅ content列: {chinese_count}/{len(df)} ({ratio:.1f}%) 包含中文")
                
                return True
                
            except Exception as e:
                print(f"  ❌ 读取文件失败: {e}")
                return False
    else:
        print("  ⚠️  无翻译结果文件")
        return False

def check_4_scripts():
    """检查4: 脚本文件"""
    print_header("检查4: 脚本文件检查")
    
    scripts = [
        ("optimized_nllb_fixed.py", "优化版翻译服务"),
        ("ultra_fast_nllb_engine.py", "超高速翻译引擎"),
        ("apt_ultra_fast_translation.py", "Web翻译界面"),
        ("apt_translation_app.py", "基础翻译界面"),
        ("test_nllb_api.py", "API测试脚本"),
        ("test_optimized_batch.py", "批量测试脚本"),
        ("nllb_performance_monitor.py", "性能监控"),
        ("check_gpu_speed.py", "GPU检测"),
        ("test_translation_speed.py", "速度测试"),
        ("check_translated_output.py", "结果检查"),
        ("智能优化助手.py", "智能优化助手"),
    ]
    
    all_ok = True
    
    print(f"检查 {len(scripts)} 个脚本文件:\n")
    
    for script, desc in scripts:
        if os.path.exists(script):
            # 语法检查
            try:
                result = subprocess.run(
                    ['python', '-m', 'py_compile', script],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    print(f"  ✅ {script} ({desc})")
                else:
                    print(f"  ❌ {script} ({desc}) - 语法错误")
                    all_ok = False
                    
            except Exception as e:
                print(f"  ⚠️  {script} - 检查失败: {e}")
        else:
            print(f"  ❌ {script} ({desc}) - 文件不存在")
            all_ok = False
    
    return all_ok

def check_5_web():
    """检查5: Web界面"""
    print_header("检查5: Web界面")
    
    print("[5.1] 检查Streamlit...")
    
    try:
        result = subprocess.run(
            ['streamlit', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"  ✅ Streamlit已安装: {version}")
            web_ok = True
        else:
            print(f"  ❌ Streamlit未安装")
            web_ok = False
            
    except Exception as e:
        print(f"  ❌ Streamlit检查失败: {e}")
        web_ok = False
    
    print("\n[5.2] 检查Web界面文件...")
    
    web_files = [
        ("apt_ultra_fast_translation.py", "超高速翻译界面"),
        ("apt_translation_app.py", "基础翻译界面"),
    ]
    
    for file, desc in web_files:
        if os.path.exists(file):
            print(f"  ✅ {file} ({desc})")
        else:
            print(f"  ❌ {file} ({desc}) - 不存在")
    
    if web_ok:
        print("\n[5.3] 启动说明...")
        print(f"  命令: streamlit run apt_ultra_fast_translation.py")
        print(f"  地址: http://localhost:8501")
    
    return web_ok

def generate_report(results):
    """生成检查报告"""
    print_header("检查报告总结")
    
    checks = [
        ("NLLB翻译服务", results.get('service', False)),
        ("翻译性能", results.get('performance', False)),
        ("翻译结果输出", results.get('output', False)),
        ("脚本文件", results.get('scripts', False)),
        ("Web界面", results.get('web', False)),
    ]
    
    all_passed = True
    
    print("检查结果:\n")
    
    for name, passed in checks:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {status} - {name}")
        
        if not passed:
            all_passed = False
    
    print("\n" + "="*80)
    
    if all_passed:
        print("  🎉 所有检查通过！系统运行正常")
    else:
        print("  ⚠️  部分检查失败，请查看上述详细信息")
    
    print("="*80 + "\n")
    
    # 下一步建议
    print("📋 下一步建议:\n")
    
    if not results.get('service'):
        print("  1. 启动翻译服务:")
        print("     python optimized_nllb_fixed.py")
        print()
    
    if not results.get('output'):
        print("  2. 执行翻译:")
        print("     streamlit run apt_ultra_fast_translation.py")
        print()
    
    if results.get('output'):
        print("  3. 查看翻译结果:")
        print("     python check_translated_output.py")
        print()
    
    print("  4. 启动Web界面:")
    print("     streamlit run apt_ultra_fast_translation.py")
    print("     访问: http://localhost:8501")
    print()
    
    return all_passed

def main():
    """主函数"""
    print("\n" + "="*80)
    print("  🔍 NLLB翻译系统完整检查")
    print("  版本: V3.0")
    print("="*80)
    
    results = {}
    
    # 检查1: 翻译服务
    results['service'] = check_1_service()
    
    # 检查2: 翻译性能
    results['performance'] = check_2_performance()
    
    # 检查3: 翻译结果
    results['output'] = check_3_output()
    
    # 检查4: 脚本文件
    results['scripts'] = check_4_scripts()
    
    # 检查5: Web界面
    results['web'] = check_5_web()
    
    # 生成报告
    all_passed = generate_report(results)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断检查")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] 检查失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
