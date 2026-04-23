#!/usr/bin/env python3
"""
使用Azure翻译器翻译CSV文件（包含中文跳过功能）
"""
import csv
import sys
from azure_translator import AzureTranslator

def test_azure_translate_csv(input_file, output_file):
    print("=" * 60)
    print("使用Azure翻译CSV文件（含中文跳过）")
    print("=" * 60)
    
    translator = AzureTranslator()
    
    if not translator.check_health():
        print("❌ Azure连接失败！")
        return False
    
    print(f"✓ Azure连接正常")
    print(f"📂 输入文件: {input_file}")
    print(f"📂 输出文件: {output_file}")
    
    translated_count = 0
    skipped_count = 0
    
    try:
        with open(input_file, 'r', encoding='utf-8-sig', errors='replace') as f_in, \
             open(output_file, 'w', encoding='utf-8-sig', newline='') as f_out:
            
            reader = csv.DictReader(f_in)
            fieldnames = reader.fieldnames + ['subject_zh', 'content_zh']
            writer = csv.DictWriter(f_out, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            
            for row in reader:
                subject = row.get('subject', '').strip()
                content = row.get('content', '').strip()
                
                subject_zh = translator.translate(subject)
                content_zh = translator.translate(content)
                
                if subject_zh == subject:
                    skipped_count += 1
                else:
                    translated_count += 1
                
                row['subject_zh'] = subject_zh
                row['content_zh'] = content_zh
                writer.writerow(row)
                
                print(f"  ✓ 处理中... (翻译: {translated_count}, 跳过: {skipped_count})", end='\r')
        
        print()
        print("=" * 60)
        print(f"✓ 翻译完成！")
        print(f"  翻译: {translated_count} 条")
        print(f"  跳过（中文）: {skipped_count} 条")
        print(f"  输出文件: {output_file}")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python test_azure_translate_csv.py <输入CSV文件> [输出CSV文件]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.csv', '_azure_translated.csv')
    
    test_azure_translate_csv(input_file, output_file)
