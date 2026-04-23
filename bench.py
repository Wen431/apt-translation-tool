import time, sys
sys.path.insert(0, '.')

print("1. Test Azure API latency")
t0 = time.time()
from azure_translator import AzureTranslator
t1 = time.time()
print(f"   Import: {t1-t0:.2f}s")

t0 = time.time()
translator = AzureTranslator()
t1 = time.time()
print(f"   Init: {t1-t0:.2f}s")

t0 = time.time()
ok = translator.check_health()
t1 = time.time()
print(f"   Health: {ok} in {t1-t0:.2f}s")

print("\n2. Single translate latency")
t0 = time.time()
r = translator._translate_one({"text": "Hello World", "target_lang": "zho_Hans"})
t1 = time.time()
print(f"   Result: {r}")
print(f"   Time: {t1-t0:.2f}s")

print("\n3. Batch translate (10 items)")
items = [{"text": f"Test sentence number {i} for translation", "target_lang": "zho_Hans"} for i in range(10)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
print(f"   Time: {t1-t0:.2f}s for {len(items)} items")
print(f"   Speed: {len(items)/(t1-t0):.1f} items/s")
print(f"   Sample: {results[:3]}")

print("\n4. Batch translate (100 items)")
items = [{"text": f"Test sentence number {i} for translation speed testing", "target_lang": "zho_Hans"} for i in range(100)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
print(f"   Time: {t1-t0:.2f}s for {len(items)} items")
print(f"   Speed: {len(items)/(t1-t0):.1f} items/s")

print("\n5. Batch translate (1000 items)")
items = [{"text": f"Test sentence number {i} for translation speed testing", "target_lang": "zho_Hans"} for i in range(1000)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
print(f"   Time: {t1-t0:.2f}s for {len(items)} items")
print(f"   Speed: {len(items)/(t1-t0):.1f} items/s")
