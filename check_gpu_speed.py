"""
GPU检测和性能对比
"""

import subprocess
import sys

def check_nvidia_smi():
    """检查NVIDIA GPU"""
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            print("=" * 70)
            print("✅ NVIDIA GPU 检测成功")
            print("=" * 70)
            print(result.stdout)
            return True
        else:
            print("=" * 70)
            print("❌ NVIDIA GPU 不可用")
            print("=" * 70)
            return False
    except FileNotFoundError:
        print("=" * 70)
        print("❌ nvidia-smi 命令未找到")
        print("=" * 70)
        return False

def check_pytorch_cuda():
    """检查PyTorch CUDA"""
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        
        print("\n" + "=" * 70)
        print("PyTorch CUDA 检测")
        print("=" * 70)
        
        if cuda_available:
            print(f"✅ CUDA 可用!")
            print(f"   PyTorch版本: {torch.__version__}")
            print(f"   CUDA版本: {torch.version.cuda}")
            print(f"   可用GPU数量: {torch.cuda.device_count()}")
            
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                print(f"\n   GPU {i}:")
                print(f"     名称: {props.name}")
                print(f"     总内存: {props.total_memory / (1024**3):.2f} GB")
                print(f"     计算能力: {props.major}.{props.minor}")
        else:
            print("❌ CUDA 不可用")
            print("   可能原因:")
            print("     1. 未安装NVIDIA驱动")
            print("     2. 未安装CUDA")
            print("     3. PyTorch未安装CUDA版本")
        
        return cuda_available
        
    except ImportError:
        print("\n❌ PyTorch 未安装")
        return False

def performance_comparison():
    """性能对比"""
    print("\n" + "=" * 70)
    print("性能对比")
    print("=" * 70)
    
    scenarios = [
        ("当前API (远程服务)", 5, 1000000),
        ("优化后API (本地服务)", 50, 1000000),
        ("CPU本地模型", 500, 1000000),
        ("GPU本地模型 (RTX 3080)", 5000, 1000000),
        ("GPU本地模型 (RTX 4090)", 10000, 1000000),
    ]
    
    print(f"\n{'方案':<35} {'速度(条/秒)':<15} {'100万行耗时':<20} {'评分'}")
    print("-" * 90)
    
    for name, speed, rows in scenarios:
        time_seconds = rows / speed
        
        if time_seconds < 60:
            time_str = f"{time_seconds:.0f}秒"
            rating = "⭐⭐⭐⭐⭐"
        elif time_seconds < 3600:
            time_str = f"{time_seconds/60:.1f}分钟"
            rating = "⭐⭐⭐⭐" if time_seconds < 600 else "⭐⭐"
        else:
            time_str = f"{time_seconds/3600:.1f}小时"
            rating = "⭐"
        
        print(f"{name:<35} {speed:<15} {time_str:<20} {rating}")
    
    print("\n" + "=" * 70)

def install_guide():
    """安装指南"""
    print("\n" + "=" * 70)
    print("GPU加速安装指南")
    print("=" * 70)
    
    print("\n📋 步骤1: 检查硬件")
    print("   运行: nvidia-smi")
    print("   要求: NVIDIA显卡，8GB+显存")
    
    print("\n📋 步骤2: 安装PyTorch GPU版本")
    print("   # CUDA 11.8")
    print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
    print()
    print("   # CUDA 12.1")
    print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    
    print("\n📋 步骤3: 安装transformers")
    print("   pip install transformers accelerate")
    
    print("\n📋 步骤4: 下载模型（首次使用）")
    print("   模型会自动下载: facebook/nllb-200-distilled-600M")
    print("   模型大小: ~3GB")
    
    print("\n📋 步骤5: 启动GPU加速服务")
    print("   python ultra_fast_nllb_engine.py")
    
    print("\n" + "=" * 70)

def main():
    print("\n" + "=" * 70)
    print("  GPU加速检测工具")
    print("=" * 70)
    
    # 检查NVIDIA
    has_nvidia = check_nvidia_smi()
    
    # 检查PyTorch
    has_cuda = check_pytorch_cuda()
    
    # 性能对比
    performance_comparison()
    
    # 安装指南
    if not has_cuda:
        install_guide()
    
    print("\n" + "=" * 70)
    print("检测完成")
    print("=" * 70)

if __name__ == "__main__":
    main()
