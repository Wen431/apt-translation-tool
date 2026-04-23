import requests
import time

# 测试模拟web服务器调用
texts = ["Teaching Assistant at Geneva Academy", "International Humanitarian Law", "Request to connect"]

# 模拟translate_batch函数
translations = []
batch_size = 32

for i in range(0, len(texts), batch_size):
    batch = texts[i:i+batch_size]
    data = {
        "texts": batch,
        "source_lang": "eng_Latn",
        "target_lang": "zho_Hans"
    }
    print(f"发送: {data}")
    response = requests.post("http://localhost:8001/translate/batch", json=data, timeout=30)
    if response.status_code == 200:
        result = response.json()
        print(f"收到: {result}")
        translations.extend(result.get('translated_texts', batch))
    else:
        translations.extend(batch)

print(f"\n最终结果: {translations}")