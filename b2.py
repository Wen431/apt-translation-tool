import time, sys
sys.path.insert(0, '.')
from azure_translator import AzureTranslator

translator = AzureTranslator()

print("Test: 100 items batch")
items = [{"text": f"Email subject number {i} about project update", "target_lang": "zho_Hans"} for i in range(100)]
t0 = time.time()
results = translator.translate_mixed_batch(items)
t1 = time.time()
print(f"Time: {t1-t0:.2f}s, Speed: {100/(t1-t0):.1f} items/s")
print(f"Sample: {results[:3]}")
