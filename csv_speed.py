import csv, time, os

t0 = time.time()
with open("correct_big_test.csv", 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.reader(f)
    cols = next(reader)
    data = []
    for i, row in enumerate(reader):
        if i >= 5: break
        data.append(row)
t1 = time.time()
print(f"CSV read 5 rows: {t1-t0:.3f}s, cols={len(cols)}")

t0 = time.time()
s = os.path.getsize("correct_big_test.csv")
t1 = time.time()
print(f"os.path.getsize: {t1-t0:.6f}s, size={s/1024/1024:.1f}MB")
