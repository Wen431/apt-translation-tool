import requests, time
try:
    r = requests.get("http://localhost:8001/health", timeout=3)
    print(f"Health: {r.status_code}")
except Exception as e:
    print(f"Error: {e}")

try:
    t0 = time.time()
    r = requests.post("http://localhost:8001/translate", json={"text": "Hello World"}, timeout=30)
    t1 = time.time()
    print(f"Single: {r.status_code} in {t1-t0:.2f}s - {r.json()}")
except Exception as e:
    print(f"Translate error: {e}")
