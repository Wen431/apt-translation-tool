import os
import sys

# 修复所有CSV文件
csv_files = []
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.csv'):
            csv_files.append(os.path.join(root, file))

print(f"找到 {len(csv_files)} 个CSV文件")

for csv_file in csv_files:
    try:
        # 读取文件（使用GBK编码）
        with open(csv_file, 'r', encoding='gbk', errors='replace') as f:
            content = f.read()
        
        # 写入UTF-8编码
        with open(csv_file, 'w', encoding='utf-8-sig') as f:
            f.write(content)
        
        print(f"✅ 已修复: {csv_file}")
    except Exception as e:
        print(f"❌ 失败: {csv_file} - {e}")

print("修复完成！")