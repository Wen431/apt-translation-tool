import pandas as pd
import requests

# 直接模拟 web_server_3000.py 的 translate_batch 函数
def translate_batch(texts, src_lang='en', tgt_lang='zh', batch_size=32):
    if not texts:
        return []
    
    try:
        url = "http://localhost:8001/translate/batch"
        all_results = []
        
        lang_map = {'en': 'eng_Latn', 'zh': 'zho_Hans'}
        source_lang = lang_map.get(src_lang, 'eng_Latn')
        target_lang = lang_map.get(tgt_lang, 'zho_Hans')
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            data = {
                'texts': batch,
                'source_lang': source_lang,
                'target_lang': target_lang
            }
            print(f"发送请求: {data}")
            response = requests.post(url, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f"收到响应: {result}")
                all_results.extend(result.get('translated_texts', batch))
            else:
                print(f"错误: {response.status_code}")
                all_results.extend(batch)
        
        return all_results
    except Exception as e:
        print(f"异常: {e}")
        import traceback
        traceback.print_exc()
        return texts

# 测试
test_texts = ["Hello World", "Teaching Assistant at Geneva Academy"]
result = translate_batch(test_texts)
print(f"\n最终结果: {result}")