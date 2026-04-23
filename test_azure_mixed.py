from azure_translator import AzureTranslator
import time
import os

translator = AzureTranslator()

# 测试多语言并发翻译
test_items = [
    {"text": f"Line {i}: The quick brown fox jumps over the lazy dog.", "target_lang": "zho_Hans"}
    for i in range(20)
]

print(f"🚀 开始并发翻译 {len(test_items)} 条文本...")
start = time.time()
results = translator.translate_mixed_batch(test_items)
end = time.time()

for i, res in enumerate(results[:3]):
    print(f"Result {i}: {res}")
print(f"...")
print(f"⏱️  耗时: {end - start:.2f}s (平均 { (end-start)/len(test_items) :.2f}s/条)")
