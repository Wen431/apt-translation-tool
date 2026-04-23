#!/usr/bin/env python3
"""NLLB 本地翻译服务 - 优化版"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from concurrent.futures import ThreadPoolExecutor
import asyncio

app = FastAPI(title="NLLB本地翻译服务")

print("正在加载 NLLB 模型...")
model_name = "facebook/nllb-200-distilled-600M"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
model.eval()
print(f"模型加载成功! 使用设备: {device}")

LANG_MAP = {
    'eng_Latn': 'eng_Latn',
    'zho_Hans': 'zho_Hans'
}

executor = ThreadPoolExecutor(max_workers=8)

def translate_nllb(texts, src_lang='eng_Latn', tgt_lang='zho_Hans'):
    if not texts:
        return texts
    
    if isinstance(texts, str):
        texts = [texts]
    
    results = []
    max_len = 200
    
    tgt_id = tokenizer.convert_tokens_to_ids(tgt_lang)
    
    for text in texts:
        try:
            tokenizer.src_lang = src_lang
            inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            with torch.no_grad():
                output = model.generate(
                    **inputs,
                    forced_bos_token_id=tgt_id,
                    max_length=max_len,
                    num_beams=1,
                    early_stopping=True
                )
            
            translated = tokenizer.decode(output[0], skip_special_tokens=True)
            results.append(translated)
        except Exception as e:
            print(f"翻译错误: {e}")
            results.append(text)
    
    return results if len(results) > 1 else results[0]

class BatchRequest(BaseModel):
    texts: List[str]
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

@app.get("/health")
def health():
    return {"status": "ok", "model": model_name, "device": str(device)}

@app.post("/translate/batch")
def translate_batch(request: BatchRequest):
    src = LANG_MAP.get(request.source_lang, 'eng_Latn')
    tgt = LANG_MAP.get(request.target_lang, 'zho_Hans')
    
    if not request.texts:
        return {"translated_texts": [], "batch_size": 0}
    
    results = translate_nllb(request.texts, src, tgt)
    
    return {
        "translated_texts": results,
        "batch_size": len(request.texts)
    }

if __name__ == "__main__":
    print(f"\n启动 NLLB 本地翻译服务...")
    print(f"模型: {model_name}")
    print(f"设备: {device}")
    uvicorn.run(app, host="0.0.0.0", port=8001)