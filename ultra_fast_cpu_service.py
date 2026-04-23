#!/usr/bin/env python3
"""
超高速CPU优化翻译服务
针对无GPU环境优化，目标50-100行/s
"""
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import concurrent.futures
import threading
import queue
import time
from collections import defaultdict
import re
from azure_translator import AzureTranslator

app = FastAPI(title="超高速CPU翻译服务")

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

# 中文检测正则
chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')

def is_chinese_text(text: str) -> bool:
    """快速中文检测"""
    if not text or not text.strip():
        return False
    if chinese_pattern.search(text):
        return True
    if len(text.strip()) < 10:
        return False
    chinese_chars = len(chinese_pattern.findall(text))
    total_chars = len([c for c in text if c.strip()])
    return (chinese_chars / total_chars) > 0.3

# 翻译缓存和线程池
translation_cache = {}
cache_lock = threading.Lock()
executor = concurrent.futures.ThreadPoolExecutor(max_workers=20)

def get_cached_translation(text: str) -> Optional[str]:
    """获取缓存翻译"""
    with cache_lock:
        return translation_cache.get(text)

def set_cached_translation(text: str, translation: str):
    """设置缓存翻译"""
    with cache_lock:
        if len(translation_cache) < 10000:  # 限制缓存大小
            translation_cache[text] = translation

def translate_text_async(text: str) -> str:
    """异步翻译单个文本"""
    if is_chinese_text(text):
        return text
    
    cached = get_cached_translation(text)
    if cached:
        return cached
    
    try:
        result = azure_translator.translate(text)
        set_cached_translation(text, result)
        return result
    except Exception:
        return text

@app.get("/health")
async def health():
    return {
        "status": "ok", 
        "message": "超高速CPU翻译服务运行中",
        "cache_size": len(translation_cache),
        "max_workers": 20
    }

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本"""
    if is_chinese_text(request.text):
        return {
            "translated_text": request.text,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    
    cached = get_cached_translation(request.text)
    if cached:
        return {
            "translated_text": cached,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    
    try:
        result = azure_translator.translate(request.text)
        set_cached_translation(request.text, result)
        return {
            "translated_text": result,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译 - 并发处理"""
    if not request.texts:
        return {"translated_texts": []}
    
    # 过滤中文和缓存
    to_translate = []
    indices = []
    results = [""] * len(request.texts)
    
    for i, text in enumerate(request.texts):
        if is_chinese_text(text):
            results[i] = text
        else:
            cached = get_cached_translation(text)
            if cached:
                results[i] = cached
            else:
                to_translate.append(text)
                indices.append(i)
    
    # 并发翻译
    if to_translate:
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            future_to_index = {
                executor.submit(translate_text_async, text): idx 
                for text, idx in zip(to_translate, indices)
            }
            
            for future in concurrent.futures.as_completed(future_to_index):
                idx = future_to_index[future]
                try:
                    results[idx] = future.result()
                except Exception:
                    results[idx] = to_translate[indices.index(idx)]
    
    return {"translated_texts": results}

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: MixedBatchRequest):
    """混合批量翻译 - 高度优化"""
    if not request.items:
        return []
    
    # 并发翻译所有项目
    def translate_item(item):
        if is_chinese_text(item.text):
            return {"translated_text": item.text}
        
        cached = get_cached_translation(item.text)
        if cached:
            return {"translated_text": cached}
        
        try:
            result = azure_translator.translate(item.text)
            set_cached_translation(item.text, result)
            return {"translated_text": result}
        except Exception:
            return {"translated_text": item.text}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(translate_item, request.items))
    
    return results

if __name__ == "__main__":
    print("🚀 启动超高速CPU翻译服务...")
    print("🌐 服务地址: http://localhost:8001")
    print("📊 健康检查: http://localhost:8001/health")
    print("⚡ 目标速度: 50-100 行/s (CPU优化)")
    print("💾 翻译缓存: 启用")
    print("🔄 并发线程: 20")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
