import time
import requests

# 测试批量翻译速度
test_texts = [f"Test message number {i}" for i in range(100)]

start = time.time()
r = requests.post('http://localhost:8001/translate/batch', json={'texts': test_texts})
elapsed = time.time() - start

if r.status_code == 200:
    result = r.json()
    batch_size = result.get('batch_size', 0)
    speed = batch_size / elapsed if elapsed > 0 else 0
    print(f"批量翻译 {batch_size} 条")
    print(f"耗时: {elapsed:.2f} 秒")
    print(f"速度: {speed:.1f} 条/秒")
else:
    print(f"错误: {r.status_code}")