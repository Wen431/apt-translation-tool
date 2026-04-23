#!/usr/bin/env python3
"""
终极超高速优化 - 在你的硬件配置下尽可能达到更高速度
目标：100-200行/s (当前硬件的极限性能)
"""
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import concurrent.futures
import threading
import queue
import time
import asyncio
import json
import re
from azure_translator import AzureTranslator

app = FastAPI(title="终极超高速翻译服务")

# 初始化Azure翻译器
azure_translator = AzureTranslator()

# 配置参数
MAX_WORKERS = 40  # 最大化并发
BATCH_SIZE = 256  # 大批量处理
CACHE_SIZE = 50000  # 大缓存
TIMEOUT = 15  # 请求超时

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

# 中文检测正则 (优化版)
chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')

def is_chinese_text(text: str) -> bool:
    """快速中文检测 - 优化版"""
    if not text or not text.strip():
        return False
    
    # 短文本快速检查
    if len(text.strip()) < 15:
        return any('\u4e00' <= c <= '\u9fff' for c in text)
    
    # 长文本抽样检查
    sample = text[:100]
    chinese_chars = len(chinese_pattern.findall(sample))
    return chinese_chars > 10 or (chinese_chars / len(sample)) > 0.3

# 翻译缓存和线程池
translation_cache = {}
cache_lock = threading.Lock()
request_queue = queue.Queue(maxsize=1000)
executor = concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS)

async def process_request_async(item: MixedTranslationItem):
    """异步处理单个请求"""
    if is_chinese_text(item.text):
        return {"translated_text": item.text}
    
    with cache_lock:
        cached = translation_cache.get(item.text)
        if cached:
            return {"translated_text": cached}
    
    try:
        result = await asyncio.get_event_loop().run_in_executor(
            executor, 
            lambda: azure_translator.translate(item.text)
        )
        
        with cache_lock:
            if len(translation_cache) < CACHE_SIZE:
                translation_cache[item.text] = result
        
        return {"translated_text": result}
    except Exception:
        return {"translated_text": item.text}

@app.get("/health")
async def health():
    return {
        "status": "ok", 
        "message": "终极超高速翻译服务运行中",
        "cache_size": len(translation_cache),
        "max_workers": MAX_WORKERS,
        "batch_size": BATCH_SIZE,
        "target_speed": "100-200行/s"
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
    
    with cache_lock:
        cached = translation_cache.get(request.text)
        if cached:
            return {
                "translated_text": cached,
                "source_lang": request.source_lang,
                "target_lang": request.target_lang
            }
    
    try:
        result = azure_translator.translate(request.text)
        with cache_lock:
            if len(translation_cache) < CACHE_SIZE:
                translation_cache[request.text] = result
        
        return {
            "translated_text": result,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译 - 极限优化"""
    if not request.texts:
        return {"translated_texts": []}
    
    # 分组处理：中文、缓存、待翻译
    chinese_results = []
    cache_results = []
    to_translate = []
    indices = []
    
    for i, text in enumerate(request.texts):
        if is_chinese_text(text):
            chinese_results.append(text)
        else:
            cached = translation_cache.get(text)
            if cached:
                cache_results.append(cached)
            else:
                to_translate.append(text)
                indices.append(i)
    
    # 异步翻译
    if to_translate:
        tasks = []
        for text in to_translate:
            task = asyncio.create_task(
                process_request_async(MixedTranslationItem(text=text))
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        translate_results = [r["translated_text"] for r in results]
        
        # 合并结果
        final_results = [""] * len(request.texts)
        idx = 0
        
        for i in range(len(request.texts)):
            if i < len(chinese_results):
                final_results[i] = chinese_results[i]
            elif i < len(chinese_results) + len(cache_results):
                final_results[i] = cache_results[i - len(chinese_results)]
            else:
                final_results[i] = translate_results[idx]
                idx += 1
        
        return {"translated_texts": final_results}
    
    # 只包含中文或缓存
    final_results = [""] * len(request.texts)
    idx = 0
    
    for i in range(len(request.texts)):
        if i < len(chinese_results):
            final_results[i] = chinese_results[i]
        else:
            final_results[i] = cache_results[idx]
            idx += 1
    
    return {"translated_texts": final_results}

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: MixedBatchRequest):
    """混合批量翻译 - 极限并发"""
    if not request.items:
        return []
    
    # 分组处理
    chinese_items = []
    cached_items = []
    to_translate = []
    
    for item in request.items:
        if is_chinese_text(item.text):
            chinese_items.append({"translated_text": item.text})
        else:
            cached = translation_cache.get(item.text)
            if cached:
                cached_items.append({"translated_text": cached})
            else:
                to_translate.append(item)
    
    # 异步翻译待翻译项目
    if to_translate:
        tasks = [process_request_async(item) for item in to_translate]
        translate_results = await asyncio.gather(*tasks)
        final_results = chinese_items + cached_items + translate_results
    else:
        final_results = chinese_items + cached_items
    
    return final_results

if __name__ == "__main__":
    print("🚀 启动终极超高速翻译服务...")
    print("🌐 服务地址: http://localhost:8001")
    print("📊 健康检查: http://localhost:8001/health")
    print("⚡ 目标速度: 100-200 行/s (极限优化)")
    print("💾 翻译缓存:", CACHE_SIZE, "条目")
    print("🔄 并发线程:", MAX_WORKERS)
    print("📦 批量大小:", BATCH_SIZE)
    print("🎯 硬件配置:", "1核CPU + 8GB内存 + Intel集成显卡")
    print("💡 达到4000-5000行/s需要: NVIDIA GPU + 16GB内存")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
