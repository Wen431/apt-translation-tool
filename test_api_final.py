import requests
import json

# 测试实际翻译
test_data = {
    "texts": ["Teaching Assistant at Geneva Academy", "International Humanitarian Law", "Request to connect with members"],
    "source_lang": "eng_Latn",
    "target_lang": "zho_Hans"
}

print("发送请求到8001...")
print(f"数据: {json.dumps(test_data)}")

r = requests.post('http://localhost:8001/translate/batch', json=test_data)
print(f"响应: {r.status_code}")
print(f"结果: {r.json()}")