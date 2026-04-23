import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

print("加载模型...")
model_name = "facebook/nllb-200-distilled-600M"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

text = "Hello World"

# 使用 NLLB 的正确翻译方式
tokenizer.src_lang = "eng_Latn"
inputs = tokenizer(text, return_tensors="pt", padding=True)

# forced_bos_token_id 是目标语言ID
zho_hans_id = tokenizer.convert_tokens_to_ids("zho_Hans")
print(f"zho_Hans ID: {zho_hans_id}")

with torch.no_grad():
    output = model.generate(
        **inputs,
        forced_bos_token_id=zho_hans_id,
        max_length=200
    )

result = tokenizer.decode(output[0], skip_special_tokens=True)
print(f"原文: {text}")
print(f"译文: {result}")