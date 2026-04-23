import os
for f in sorted(os.listdir('.')):
    if f.endswith('.csv'):
        size = os.path.getsize(f)
        with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
            lines = sum(1 for _ in fp)
        print(f"{f}: {size/1024:.1f}KB, {lines} lines")
