import time, sys
sys.path.insert(0, '.')
from azure_translator import AzureTranslator

translator = AzureTranslator()
print("Health:", translator.check_health())

print("\nTest 1000 items:")
items = [{"text": f"Email subject {i} about project update meeting", "target_lang": "zho_Hans"} for i in range(1000)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
speed = 1000/(t1-t0)
print(f"Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s")
print(f"Rows/s (2 cols): {speed/2:.1f}")
print(f"Sample: {results[:3]}")
