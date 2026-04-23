"""
智能优化助手
自动检测系统环境并提供最佳优化方案
"""

import subprocess
import sys
import os

def print_header():
    """打印标题"""
    print("\n" + "="*70)
    print("  🚀 NLLB翻译系统智能优化助手 V3.0")
    print("="*70)
    print()

def check_python():
    """检查Python"""
    print("[1/8] 检查Python环境...")
    try:
        version = sys.version.split()[0]
        print(f"    ✅ Python {version} 已安装")
        return True
    except:
        print("    ❌ Python未安装")
        return False

def check_gpu():
    """检查GPU"""
    print("\n[2/8] 检查GPU加速...")
    
    has_nvidia = False
    gpu_info = "未检测到NVIDIA GPU"
    
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                if 'GeForce' in line or 'RTX' in line or 'Tesla' in line or 'Quadro' in line:
                    gpu_info = line.strip()
                    has_nvidia = True
                    break
            if has_nvidia:
                print(f"    ✅ {gpu_info}")
            else:
                print(f"    ⚠️  {gpu_info}")
    except:
        pass
    
    return has_nvidia, gpu_info

def check_cuda():
    """检查CUDA"""
    print("\n[3/8] 检查CUDA...")
    
    has_cuda = False
    cuda_version = "未安装"
    
    try:
        import torch
        has_cuda = torch.cuda.is_available()
        if has_cuda:
            cuda_version = torch.version.cuda
            print(f"    ✅ CUDA {cuda_version} 已安装")
            print(f"    ✅ PyTorch {torch.__version__} 已安装")
        else:
            print("    ⚠️  CUDA不可用")
            print(f"    ℹ️  PyTorch {torch.__version__} 已安装 (CPU版本)")
    except ImportError:
        print("    ❌ PyTorch未安装")
    except Exception as e:
        print(f"    ⚠️  检查失败: {e}")
    
    return has_cuda, cuda_version

def check_transformers():
    """检查transformers"""
    print("\n[4/8] 检查transformers...")
    
    has_transformers = False
    
    try:
        import transformers
        version = transformers.__version__
        print(f"    ✅ transformers {version} 已安装")
        has_transformers = True
    except ImportError:
        print("    ❌ transformers未安装")
    except Exception as e:
        print(f"    ⚠️  检查失败: {e}")
    
    return has_transformers

def analyze_performance():
    """分析性能"""
    print("\n[5/8] 分析当前性能...")
    
    try:
        import requests
        response = requests.get('http://localhost:8001/health', timeout=2)
        if response.status_code == 200:
            data = response.json()
            print(f"    ✅ 翻译服务运行中")
            print(f"    ℹ️  缓存大小: {data.get('cache_size', 0)} 条")
            
            # 测试速度
            print(f"    ℹ️  测试翻译速度...")
            
            test_texts = ["Hello world"] * 10
            import time
            start = time.time()
            response = requests.post(
                'http://localhost:8001/translate/batch',
                json={'texts': test_texts, 'source_lang': 'eng_Latn', 'target_lang': 'zho_Hans'},
                timeout=30
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                speed = len(test_texts) / elapsed
                print(f"    📊 当前速度: {speed:.1f} 条/秒")
                return speed
        else:
            print("    ⚠️  翻译服务未运行")
    except Exception as e:
        print(f"    ⚠️  无法测试速度: {e}")
    
    return 0

def recommend_solution(has_gpu, has_cuda, has_transformers, current_speed):
    """推荐解决方案"""
    print("\n[6/8] 推荐优化方案...")
    
    print("\n" + "="*70)
    print("  📋 优化方案对比")
    print("="*70)
    
    if has_gpu and has_cuda:
        # 最佳方案：GPU加速
        print("\n  ⭐ 方案A: GPU本地模型（推荐）")
        print("  ─────────────────────────────────────────")
        print("  ✅ 优势:")
        print("     • 速度: 1000-5000 条/秒")
        print("     • 100万行: 3-10 分钟")
        print("     • 完全离线")
        print("     • 无API限制")
        print("  ⚠️  要求:")
        print("     • 下载3GB模型")
        print("     • NVIDIA GPU (8GB+ 显存)")
        print()
        
        print("  📝 启动命令:")
        print("     python ultra_fast_nllb_engine.py")
        print()
        
        expected_speed = 3000
        improvement = f"{expected_speed/current_speed:.0f}倍" if current_speed > 0 else "N/A"
        
    else:
        # 次优方案：CPU本地模型
        print("\n  ⭐ 方案A: CPU本地模型（推荐）")
        print("  ─────────────────────────────────────────")
        print("  ✅ 优势:")
        print("     • 速度: 50-200 条/秒")
        print("     • 100万行: 1.5-5 小时")
        print("     • 无GPU要求")
        print("     • 完全离线")
        print("  ⚠️  要求:")
        print("     • 下载3GB模型")
        print("     • 8GB+ 内存")
        print()
        
        print("  📝 启动命令:")
        print("     python ultra_fast_nllb_engine.py")
        print()
        
        expected_speed = 100
        improvement = f"{expected_speed/current_speed:.0f}倍" if current_speed > 0 else "N/A"
    
    # 备选方案
    print("  📌 方案B: 优化当前API服务")
    print("  ─────────────────────────────────────────")
    print("  ✅ 优势:")
    print("     • 速度: 5-10 条/秒")
    print("     • 100万行: 28-56 小时")
    print("     • 无需下载模型")
    print("     • 已配置完成")
    print("  ⚠️  劣势:")
    print("     • 速度较慢")
    print("     • 需要网络")
    print()
    
    print(f"  📊 性能提升: 约 {improvement}")
    
    print("\n" + "="*70)
    
    return expected_speed

def check_translated_files():
    """检查已翻译文件"""
    print("\n[7/8] 检查翻译结果...")
    
    translation_dir = "translation_results"
    
    if os.path.exists(translation_dir):
        files = [f for f in os.listdir(translation_dir) if f.endswith('.csv')]
        
        if files:
            print(f"    ✅ 找到 {len(files)} 个翻译结果文件")
            for f in files:
                path = os.path.join(translation_dir, f)
                size = os.path.getsize(path) / (1024*1024*1024)  # GB
                print(f"       📄 {f} ({size:.2f} GB)")
        else:
            print("    ℹ️  未找到翻译结果文件")
    else:
        print("    ℹ️  翻译结果目录不存在")
    
    print()

def show_next_steps(expected_speed):
    """显示下一步"""
    print("[8/8] 下一步操作...")
    
    print("\n" + "="*70)
    print("  🎯 推荐操作")
    print("="*70)
    print()
    
    if expected_speed >= 1000:
        print("  1️⃣  启动GPU翻译服务（推荐）")
        print("      命令: python ultra_fast_nllb_engine.py")
        print("      预期: 3-10分钟完成100万行")
        print()
    
    print("  2️⃣  启动Web界面")
    print("      命令: streamlit run apt_ultra_fast_translation.py")
    print()
    
    print("  3️⃣  测试翻译速度")
    print("      命令: python test_translation_speed.py")
    print()
    
    print("  4️⃣  查看翻译结果")
    print("      命令: python check_translated_output.py")
    print()
    
    print("="*70)
    print()

def main():
    """主函数"""
    print_header()
    
    # 检查环境
    has_python = check_python()
    has_gpu, gpu_info = check_gpu()
    has_cuda, cuda_version = check_cuda()
    has_transformers = check_transformers()
    
    # 分析性能
    current_speed = analyze_performance()
    
    # 推荐方案
    expected_speed = recommend_solution(has_gpu, has_cuda, has_transformers, current_speed)
    
    # 检查文件
    check_translated_files()
    
    # 下一步
    show_next_steps(expected_speed)
    
    # 估算时间
    print("\n" + "="*70)
    print("  ⏱️  时间估算（100万行数据）")
    print("="*70)
    
    if expected_speed >= 1000:
        print(f"\n  GPU模式: {1000000/expected_speed/60:.1f} 分钟 ✅")
    elif expected_speed >= 50:
        print(f"\n  CPU本地模型: {1000000/expected_speed/60:.1f} 小时 ⚠️")
    else:
        print(f"\n  API服务: {1000000/expected_speed/3600:.1f} 小时 ❌")
    
    print("\n" + "="*70)
    print()
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n[INFO] 用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
