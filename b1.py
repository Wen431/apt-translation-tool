import time, sys
sys.path.insert(0, '.')
from azure_translator import AzureTranslator

translator = AzureTranslator()
print("Health:", translator.check_health())

t0 = time.time()
r = translator._translate_one({"text": "Hello World", "target_lang": "zho_Hans"})
t1 = time.time()
print(f"Single: '{r}' in {t1-t0:.2f}s")
