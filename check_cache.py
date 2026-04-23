import os
path = os.path.expanduser('~/.cache/huggingface/hub/models--facebook--nllb-200-distilled-600M')
for f in os.listdir(path):
    full_path = os.path.join(path, f)
    if os.path.isfile(full_path):
        size_mb = os.path.getsize(full_path) / 1024 / 1024
        print(f"{f}: {size_mb:.1f}MB")