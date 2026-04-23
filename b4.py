import time, sys, os
sys.path.insert(0, '.')

os.environ['AZURE_MAX_WORKERS'] = '200'

from azure_translator import AzureTranslator
translator = AzureTranslator()

print(f"Workers: {AzureTranslator.__module__}")

print("Test: 1000 items, batch=10, workers=200")
import azure_translator as at
at.MAX_WORKERS = 200
at.RPM_LIMIT = 10000
translator2 = AzureTranslator()

items = [{"text": f"Email subject {i} about meeting", "target_lang": "zho_Hans"} for i in range(1000)]
t0 = time.time()
results = translator2.translate_mixed_batch(items)
t1 = time.time()
speed = 1000/(t1-t0)
print(f"Time: {t1-t0:.2f}s, Speed: {speed:.1f} items/s, {speed/2:.1f} rows/s")
