import time
import requests

# 测试NLLB翻译速度
texts = [f"Test message number {i}" for i in range(10)]

start = time.time()
r = requests.post('http://localhost:8001/translate/batch', json={'texts': texts}, timeout=60)
elapsed = time.time() - start

if r.status_code == 200:
    result = r.json()
    print(f"翻译 {result['batch_size']} 条")
    print(f"耗时: {elapsed:.2f} 秒")
    print(f"速度: {result['batch_size']/elapsed:.1f} 条/秒")
else:
    print(f"错误: {r.status_code}")