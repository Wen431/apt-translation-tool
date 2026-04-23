"""
快速CSV预览脚本 - 适用于超大文件
只读取头部和前100行
"""
import pandas as pd
import os

def quick_preview(file_path, max_rows=100):
    """快速预览CSV文件"""
    print(f"正在快速预览文件: {file_path}")
    print(f"文件大小: {os.path.getsize(file_path) / (1024*1024):.2f} MB")
    
    # 只读取前max_rows行来快速预览
    try:
        # 先读取一行确定列
        df_sample = pd.read_csv(file_path, nrows=max_rows, encoding='utf-8')
        encoding_used = 'utf-8'
    except:
        try:
            df_sample = pd.read_csv(file_path, nrows=max_rows, encoding='gbk')
            encoding_used = 'gbk'
        except:
            try:
                df_sample = pd.read_csv(file_path, nrows=max_rows, encoding='latin1')
                encoding_used = 'latin1'
            except Exception as e:
                print(f"[ERROR] 无法读取文件: {e}")
                return None
    
    print(f"[OK] 使用编码: {encoding_used}")
    
    print("\n" + "=" * 70)
    print("CSV文件结构预览")
    print("=" * 70)
    print(f"预览行数: {len(df_sample)}")
    print(f"总列数: {len(df_sample.columns)}")
    
    print("\n列名和数据类型:")
    for i, (col, dtype) in enumerate(zip(df_sample.columns, df_sample.dtypes), 1):
        sample = df_sample[col].iloc[0] if len(df_sample) > 0 else "N/A"
        sample_str = str(sample)[:50] if pd.notna(sample) else "NULL"
        print(f"  {i:2d}. {col}")
        print(f"      类型: {dtype}, 示例: {sample_str}")
    
    print("\n数据样本（前10行）:")
    print(df_sample.head(10).to_string())
    
    return df_sample

if __name__ == "__main__":
    file_path = "APT 确定(腾蛟新增）-20260407_102248 (1).csv"
    quick_preview(file_path)
