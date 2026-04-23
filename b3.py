import time, sys
sys.path.insert(0, '.')
from azure_translator import AzureTranslator

translator = AzureTranslator()

print("Test: 1000 items")
items = [{"text": f"Email subject number {i} about project update meeting schedule", "target_lang": "zho_Hans"} for i in range(1000)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
speed = 1000/(t1-t0)
print(f"Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s")
print(f"Sample: {results[:3]}")

print(f"\nEstimated rows/s (2 cols per row): {speed/2:.1f} rows/s")
