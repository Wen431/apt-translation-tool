import time
import requests

texts = [f"Test message number {i}" for i in range(100)]

start = time.time()
r = requests.post('http://localhost:8001/translate/batch', json={'texts': texts}, timeout=60)
elapsed = time.time() - start

if r.status_code == 200:
    result = r.json()
    print(f"翻译 {result['batch_size']} 条")
    print(f"耗时: {elapsed:.2f} 秒")
    print(f"速度: {result['batch_size']/elapsed:.1f} 条/秒")
    if result['translated_texts']:
        print(f"第一个结果: {result['translated_texts'][0]}")
else:
    print(f"错误: {r.status_code}")