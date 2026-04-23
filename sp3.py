import requests, time

s = requests.Session()

# Warm up
r = s.get("http://localhost:8899/health", timeout=5)
print(f"Warmup: {r.status_code}")

# Test consecutive requests
for i in range(3):
    t0 = time.time()
    r = s.get("http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
    t1 = time.time()
    print(f"Request {i+1}: {r.status_code} in {t1-t0:.3f}s")
