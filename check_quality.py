import csv, os, glob

files = sorted(glob.glob('./step3_translated/*.csv'))[:3]
for f in files:
    print(f"\n{'='*60}")
    print(f"File: {os.path.basename(f)}")
    print(f"Size: {os.path.getsize(f)/1024:.1f}KB")
    
    with open(f, 'r', encoding='utf-8-sig', errors='ignore') as fp:
        reader = csv.DictReader(fp)
        cols = reader.fieldnames or []
        print(f"Columns: {cols}")
        
        total = 0
        has_zh_col = any('zh' in c.lower() or '翻译' in c for c in cols)
        
        chinese_count = 0
        non_chinese_count = 0
        empty_count = 0
        sample_rows = []
        
        for row in reader:
            total += 1
            if total > 1000:
                break
            
            for col in cols:
                val = str(row.get(col, '')).strip()
                if not val:
                    continue
                
                is_chinese = any('\u4e00' <= c <= '\u9fff' for c in val)
                has_english = any('a' <= c <= 'z' or 'A' <= c <= 'Z' for c in val)
                
                if is_chinese and not has_english:
                    chinese_count += 1
                elif has_english and not is_chinese:
                    non_chinese_count += 1
                elif is_chinese and has_english:
                    pass
                
                if total <= 3 and ('subject' in col.lower() or 'content' in col.lower() or 'zh' in col.lower()):
                    sample_rows.append(f"  [{col}] {val[:80]}")
        
        print(f"Rows sampled: {total}")
        print(f"Pure Chinese cells: {chinese_count}")
        print(f"Pure English cells: {non_chinese_count}")
        print(f"\nSample data:")
        for s in sample_rows[:6]:
            print(s)
