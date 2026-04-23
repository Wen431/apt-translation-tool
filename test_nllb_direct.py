import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

model_name = "facebook/nllb-200-distilled-600M"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

text = "Hello World"
tokenizer.src_lang = "eng_Latn"
inputs = tokenizer(text, return_tensors="pt")

with torch.no_grad():
    output = model.generate(
        **inputs,
        forced_bos_token_id=tokenizer.lang_code_to_id["zho_Hans"],
        max_length=200
    )

result = tokenizer.decode(output[0], skip_special_tokens=True)
print(f"原文: {text}")
print(f"译文: {result}")