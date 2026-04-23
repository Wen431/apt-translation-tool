import requests
import json

# 模拟网页发送的请求
request_data = {
    "input_dir": ".",
    "columns": ["content"],
    "trim_length": 325,
    "translate_mode": "新建 _zh 字段",
    "backend": "nllb",
    "use_cluster": True,
    "use_long_sender": True,
    "use_rules": False,
    "do_split": True,
    "files": [
        {"name": "APT 确定(腾蛟新增）-20260407_102248 (1).csv", "path": ".\\APT 确定(腾蛟新增）-20260407_102248 (1).csv"}
    ]
}

print("发送请求到 web_server_3000...")
r = requests.post('http://localhost:3000/api/run', json=request_data, timeout=5)
print(f"状态码: {r.status_code}")
print(f"响应: {r.text[:500]}")