import requests, time

BASE = "http://localhost:8001"

print("1. Health")
t0 = time.time()
r = requests.get(f"{BASE}/health", timeout=120)
t1 = time.time()
print(f"   {r.status_code} in {t1-t0:.2f}s")

print("\n2. Single translate")
t0 = time.time()
r = requests.post(f"{BASE}/translate", json={"text": "Hello World"}, timeout=120)
t1 = time.time()
print(f"   {r.json()} in {t1-t0:.2f}s")

print("\n3. Batch 10")
t0 = time.time()
r = requests.post(f"{BASE}/translate/batch", json={"texts": [f"Test email {i}" for i in range(10)], "source_lang": "eng_Latn", "target_lang": "zho_Hans"}, timeout=120)
t1 = time.time()
data = r.json()
texts = data.get("translated_texts", data.get("results", []))
print(f"   {len(texts)} items in {t1-t0:.2f}s = {10/(t1-t0):.1f} items/s")
print(f"   Sample: {texts[:3]}")
