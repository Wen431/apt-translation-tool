import os
os.environ['HF_HUB_DISABLE_XSS'] = '1'
os.environ['HF_HUB_DISABLE_SYMLINKS'] = '1'

from huggingface_hub import snapshot_download

print("正在下载 NLLB 模型...")
print("这可能需要几分钟，请耐心等待...")

try:
    # 尝试下载较小的版本
    model_path = snapshot_download(
        repo_id="facebook/nllb-200-distilled-600M",
        cache_dir="./nllb_model_cache",
        local_dir_use_symlinks=False,
        resume_download=True,
    )
    print(f"下载完成! 路径: {model_path}")
except Exception as e:
    print(f"下载失败: {e}")
    print("\n尝试其他方法...")