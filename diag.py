import requests, time, os

print("1. Server check")
try:
    r = requests.get("http://localhost:8899/health", timeout=3)
    print(f"   Server: {r.status_code}")
except Exception as e:
    print(f"   Server DOWN: {e}")
    exit(1)

print("\n2. Speed test")
t0 = time.time()
r = requests.get("http://localhost:8899/api/columns?file_path=correct_big_test.csv", timeout=30)
t1 = time.time()
print(f"   Columns: {r.status_code} in {t1-t0:.3f}s")

t0 = time.time()
r = requests.get("http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
t1 = time.time()
print(f"   Preview: {r.status_code} in {t1-t0:.3f}s")

print("\n3. Results folder")
output_dir = os.path.abspath("translation_results")
print(f"   Path: {output_dir}")
print(f"   Exists: {os.path.exists(output_dir)}")
if os.path.exists(output_dir):
    files = os.listdir(output_dir)
    print(f"   Files: {files}")

print("\n4. CSV file size")
for f in os.listdir('.')[:10]:
    if f.endswith('.csv'):
        size = os.path.getsize(f)
        lines = sum(1 for _ in open(f, 'r', encoding='utf-8', errors='ignore'))
        print(f"   {f}: {size/1024:.1f}KB, {lines} lines")
