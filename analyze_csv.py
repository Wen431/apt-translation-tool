"""
分析CSV文件结构
"""
import pandas as pd
import os

def analyze_csv(file_path):
    """分析CSV文件结构"""
    df = None
    encoding_used = None
    
    print(f"正在分析文件: {file_path}")
    print(f"文件存在: {os.path.exists(file_path)}")
    
    try:
        # 尝试不同编码
        for encoding in ['utf-8', 'gbk', 'gb2312', 'latin1', 'cp1252']:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                encoding_used = encoding
                print(f"[OK] 使用编码: {encoding}")
                break
            except Exception as e:
                continue
        
        if df is None or encoding_used is None:
            print("[ERROR] 无法读取CSV文件")
            return None
        
        print("\n" + "=" * 60)
        print("CSV文件基本信息")
        print("=" * 60)
        print(f"文件路径: {file_path}")
        print(f"总行数: {len(df)}")
        print(f"总列数: {len(df.columns)}")
        
        print("\n列名列表:")
        for i, col in enumerate(df.columns, 1):
            non_null = df[col].notna().sum()
            print(f"  {i}. {col} (非空: {non_null})")
        
        print("\n数据类型:")
        print(df.dtypes)
        
        print("\n前5行数据预览:")
        print(df.head())
        
        # 统计缺失值
        print("\n缺失值统计:")
        for col in df.columns:
            missing = df[col].isna().sum()
            if missing > 0:
                print(f"  {col}: {missing} 个缺失值 ({missing/len(df)*100:.1f}%)")
        
        return df
        
    except Exception as e:
        print(f"[ERROR] 分析CSV失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    file_path = "APT 确定(腾蛟新增）-20260407_102248 (1).csv"
    df = analyze_csv(file_path)
