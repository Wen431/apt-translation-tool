import time, sys
sys.path.insert(0, '.')
from nllb_translator import NLLBTranslator

t = NLLBTranslator()

print("1. Health check")
try:
    r = t.session.get(f"{t.api_url}/health", timeout=3)
    print(f"   Status: {r.status_code}")
except Exception as e:
    print(f"   Error: {e}")
    print("   NLLB Docker service not running!")
    exit(1)

print("\n2. Single translate")
t0 = time.time()
r = t.translate("Hello World")
t1 = time.time()
print(f"   '{r}' in {t1-t0:.3f}s")

print("\n3. Batch 100 items")
texts = [f"Email subject number {i} about project update meeting" for i in range(100)]
t0 = time.time()
results = t.translate_batch(texts)
t1 = time.time()
speed = len(texts)/(t1-t0)
print(f"   Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s")
print(f"   Sample: {results[:3]}")

print("\n4. Batch 1000 items")
texts = [f"Email subject number {i} about project update meeting" for i in range(1000)]
t0 = time.time()
results = t.translate_batch(texts)
t1 = time.time()
speed = len(texts)/(t1-t0)
print(f"   Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s")
print(f"   Rows/s (2 cols): {speed/2:.1f}")

print("\n5. Mixed batch 500 items")
items = [{"text": f"Email subject {i} about meeting", "source_lang": "eng_Latn", "target_lang": "zho_Hans"} for i in range(500)]
t0 = time.time()
results = t.translate_mixed_batch(items)
t1 = time.time()
speed = 500/(t1-t0)
print(f"   Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s")
print(f"   Rows/s (2 cols): {speed/2:.1f}")
