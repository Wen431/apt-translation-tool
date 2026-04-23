import time, sys
sys.path.insert(0, '.')
from nllb_translator import NLLBTranslator

t = NLLBTranslator()

print("Health:", t.session.get(f"{t.api_url}/health", timeout=5).status_code)

print("\nSingle:")
t0 = time.time()
r = t.translate("Hello World")
t1 = time.time()
print(f"  '{r}' in {t1-t0:.3f}s")

print("\nBatch 128:")
texts = [f"Email subject {i} about project meeting" for i in range(128)]
t0 = time.time()
results = t.translate_batch(texts)
t1 = time.time()
print(f"  {len(texts)} items in {t1-t0:.2f}s = {len(texts)/(t1-t0):.0f} items/s")

print("\nBatch 500:")
texts = [f"Email subject {i} about project meeting" for i in range(500)]
t0 = time.time()
results = t.translate_batch(texts)
t1 = time.time()
speed = len(texts)/(t1-t0)
print(f"  {len(texts)} items in {t1-t0:.2f}s = {speed:.0f} items/s")
print(f"  Rows/s: {speed/2:.0f}")
print(f"  Sample: {results[:3]}")
