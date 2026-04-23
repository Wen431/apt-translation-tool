import requests, json

# Test translate with proper body
r = requests.post("http://localhost:8899/translate/single", 
    json={"text": "Hello World", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
    timeout=30)
print(f"Translate: {r.status_code}")
if r.status_code == 200:
    print(f"Result: {r.json()}")
else:
    print(f"Error: {r.text[:200]}")

# Test batch
r2 = requests.post("http://localhost:8899/translate/batch",
    json={"texts": ["Hello", "World"], "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
    timeout=30)
print(f"Batch: {r2.status_code}")
if r2.status_code == 200:
    print(f"Result: {r2.json()}")
