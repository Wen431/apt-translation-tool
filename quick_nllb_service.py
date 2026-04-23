#!/usr/bin/env python3
"""
NLLB翻译服务 - 集成Azure翻译器
真正的翻译服务，支持中文跳过
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from azure_translator import AzureTranslator

app = FastAPI(title="NLLB翻译服务（Azure后端）")

# 初始化Azure翻译器
azure_translator = AzureTranslator()

class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

class BatchTranslationRequest(BaseModel):
    texts: List[str] = []
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

class MixedTranslationItem(BaseModel):
    text: str
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

class MixedBatchRequest(BaseModel):
    items: List[MixedTranslationItem] = []

@app.get("/health")
async def health():
    return {"status": "ok", "message": "NLLB服务运行中（Azure后端）"}

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本 - 使用Azure翻译器"""
    try:
        result = azure_translator.translate(request.text)
        return {
            "translated_text": result,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译 - 使用Azure翻译器"""
    try:
        translations = azure_translator.translate_batch(request.texts)
        return {
            "translated_texts": translations,
            "batch_size": len(request.texts)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: MixedBatchRequest):
    """批量混合翻译 - 使用Azure翻译器"""
    try:
        items = [{"text": item.text, "source_lang": item.source_lang, "target_lang": item.target_lang} 
                 for item in request.items]
        translated_texts = azure_translator.translate_mixed_batch(items)
        return {"translated_texts": translated_texts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("启动NLLB服务（Azure后端）...")
    print("服务地址: http://localhost:8001")
    print("健康检查: http://localhost:8001/health")
    print("[OK] 使用Azure OpenAI进行真正翻译")
    print("[OK] 自动跳过中文内容，提升效率")
    print("启动后测试URL: http://localhost:8001/translate")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
