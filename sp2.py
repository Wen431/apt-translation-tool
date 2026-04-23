import requests, time

print("Small file test:")
t0 = time.time()
r = requests.get("http://localhost:8899/api/columns?file_path=test.csv", timeout=10)
t1 = time.time()
print(f"  Columns: {r.status_code} in {t1-t0:.3f}s")

t0 = time.time()
r = requests.get("http://localhost:8899/api/preview?file_path=test.csv&preview_rows=5", timeout=10)
t1 = time.time()
print(f"  Preview: {r.status_code} in {t1-t0:.3f}s")

print("\nBig file test:")
t0 = time.time()
r = requests.get("http://localhost:8899/api/columns?file_path=correct_big_test.csv", timeout=30)
t1 = time.time()
print(f"  Columns: {r.status_code} in {t1-t0:.3f}s")

t0 = time.time()
r = requests.get("http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
t1 = time.time()
print(f"  Preview: {r.status_code} in {t1-t0:.3f}s")

print("\nOpen folder test:")
t0 = time.time()
r = requests.post("http://localhost:8899/api/open_folder", timeout=5, json={})
t1 = time.time()
print(f"  Open Folder: {r.status_code} in {t1-t0:.3f}s - {r.json()}")
