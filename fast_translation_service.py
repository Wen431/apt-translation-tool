#!/usr/bin/env python3
"""快速翻译服务 - 使用 Helsinki-NLP 轻量级模型"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

app = FastAPI(title="快速翻译服务")

print("正在加载翻译模型...")
model_name = "Helsinki-NLP/opus-mt-en-zh"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
model.eval()
print(f"模型加载成功! 使用设备: {device}")

def translate_batch(texts, src_lang='en', tgt_lang='zh'):
    if not texts:
        return texts
    
    if isinstance(texts, str):
        texts = [texts]
    
    results = []
    
    try:
        inputs = tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=200)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model.generate(**inputs, max_length=200)
        
        results = tokenizer.batch_decode(outputs, skip_special_tokens=True)
    except Exception as e:
        print(f"翻译错误: {e}")
        results = texts
    
    return results if len(results) > 1 else results[0]

class BatchRequest(BaseModel):
    texts: List[str]
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

@app.get("/health")
def health():
    return {"status": "ok", "model": model_name, "device": str(device)}

@app.post("/translate/batch")
def translate_batch_api(request: BatchRequest):
    if not request.texts:
        return {"translated_texts": [], "batch_size": 0}
    
    results = translate_batch(request.texts)
    
    return {
        "translated_texts": results,
        "batch_size": len(request.texts)
    }

if __name__ == "__main__":
    print(f"\n启动快速翻译服务...")
    print(f"模型: {model_name}")
    print(f"设备: {device}")
    uvicorn.run(app, host="0.0.0.0", port=8001)