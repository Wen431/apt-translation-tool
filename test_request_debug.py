import requests
import json

# 测试实际的web请求
data = {
    "input_dir": ".",
    "columns": ["content"],
    "trim_length": 325,
    "translate_mode": "新建 _zh 字段",
    "backend": "nllb",
    "files": [{"name": "APT 确定(腾蛟新增）-20260407_102248 (1).csv", "path": ".\\APT 确定(腾蛟新增）-20260407_102248 (1).csv"}]
}

print("发送请求到 web_server_3000...")
r = requests.post('http://localhost:3000/api/run', json=data, timeout=60)
print(f"状态码: {r.status_code}")
print(f"响应: {r.text}")

# 检查进度
import time
for i in range(10):
    time.sleep(2)
    r2 = requests.get('http://localhost:3000/api/progress')
    if r2.status_code == 200:
        print(f"进度: {r2.json()}")