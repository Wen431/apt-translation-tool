import requests, time
t0 = time.time()
r = requests.get("http://localhost:8899/api/columns?file_path=correct_big_test.csv", timeout=30)
t1 = time.time()
print(f"Columns: {r.status_code} in {t1-t0:.2f}s")

t0 = time.time()
r2 = requests.get("http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
t1 = time.time()
print(f"Preview: {r2.status_code} in {t1-t0:.2f}s")
