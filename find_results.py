import os, csv, glob

dirs = ['step1_split', 'step2_extracted', 'step3_translated', 'translation_results']
for d in dirs:
    p = os.path.join('.', d)
    if os.path.exists(p):
        files = os.listdir(p)
        csvs = [f for f in files if f.endswith('.csv')]
        print(f"{d}/: {csvs[:5]}")
    else:
        print(f"{d}/: NOT FOUND")

print()
for pattern in ['./**/step3_translated/*.csv', './**/step2_extracted/*.csv', './translation_results/*.csv']:
    found = glob.glob(pattern, recursive=True)
    if found:
        print(f"Found: {found[:3]}")
