"""
检查翻译结果文件
"""

import pandas as pd
import os

def check_translated_file():
    """检查翻译结果"""
    
    file_path = "translation_results/translated_APT 确定(腾蛟新增）-20260407_102248 (1).csv"
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return
    
    file_size = os.path.getsize(file_path) / (1024 * 1024 * 1024)
    print("\n" + "=" * 70)
    print("翻译结果文件检查")
    print("=" * 70)
    
    print(f"\n文件信息:")
    print(f"   路径: {file_path}")
    print(f"   大小: {file_size:.2f} GB")
    print(f"   修改时间: {pd.Timestamp.fromtimestamp(os.path.getmtime(file_path))}")
    
    # 读取前100行预览
    print(f"\n正在读取数据预览（100行）...")
    
    try:
        # 使用分块读取
        df = pd.read_csv(file_path, nrows=100, encoding='utf-8')
        
        print(f"\n✅ 数据加载成功!")
        print(f"\n基本信息:")
        print(f"   预览行数: {len(df)}")
        print(f"   列数: {len(df.columns)}")
        
        print(f"\n列名:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i:2d}. {col}")
        
        # 检查是否有翻译列
        print(f"\n检查翻译列:")
        
        zh_columns = [col for col in df.columns if '_zh' in col.lower()]
        
        if zh_columns:
            print(f"   ✅ 找到翻译列: {', '.join(zh_columns)}")
            
            # 显示翻译列的样例
            for col in zh_columns:
                print(f"\n   列 '{col}' 样例:")
                for i in range(min(3, len(df))):
                    original_col = col.replace('_zh', '')
                    if original_col in df.columns:
                        orig = str(df[original_col].iloc[i])[:50]
                        trans = str(df[col].iloc[i])[:50]
                        print(f"      {i+1}. 原文: {orig}")
                        print(f"         译文: {trans}")
        else:
            print(f"   ⚠️  未找到 _zh 后缀的翻译列")
            print(f"   可能使用了其他翻译模式")
        
        # 检查内容
        print(f"\n数据样本（前10行）:")
        print(df.head(10).to_string())
        
        # 检查是否有中文内容
        print(f"\n检查翻译质量:")
        
        # 检查subject列
        if 'subject' in df.columns:
            chinese_count = df['subject'].str.contains('[\u4e00-\u9fff]', na=False).sum()
            total = len(df)
            ratio = chinese_count / total * 100
            print(f"\n   subject列:")
            print(f"      中文内容: {chinese_count}/{total} ({ratio:.1f}%)")
        
        # 检查content列
        if 'content' in df.columns:
            chinese_count = df['content'].str.contains('[\u4e00-\u9fff]', na=False).sum()
            total = len(df)
            ratio = chinese_count / total * 100
            print(f"\n   content列:")
            print(f"      中文内容: {chinese_count}/{total} ({ratio:.1f}%)")
        
        # 估算总行数
        print(f"\n估算总行数...")
        
        # 通过文件大小估算
        sample_rows = len(df)
        sample_size = df.memory_usage(deep=True).sum() / (1024 * 1024)
        avg_row_size = sample_size / sample_rows
        
        estimated_rows = int((file_size * 1024 * 1024) / avg_row_size)
        
        print(f"   平均每行大小: {avg_row_size:.2f} KB")
        print(f"   估算总行数: {estimated_rows:,} 行")
        
        print("\n" + "=" * 70)
        print("✅ 翻译结果检查完成")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ 读取失败: {e}")
        import traceback
        traceback.print_exc()
        
        print("\n" + "=" * 70)
        print("❌ 检查失败")
        print("=" * 70)

if __name__ == "__main__":
    check_translated_file()
