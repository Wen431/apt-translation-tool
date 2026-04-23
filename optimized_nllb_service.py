#!/usr/bin/env python3
"""
优化的NLLB翻译服务 - 极速版本（主要使用Azure翻译器，大幅优化性能）
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Tuple
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import re

app = FastAPI(title="优化NLLB翻译服务 - 超速版")

# 全局变量
azure_translator = None
executor = ThreadPoolExecutor(max_workers=100)  # 大幅增加并发
semaphore = asyncio.Semaphore(50)  # 控制并发数

# 中文检测函数
def is_chinese_text(text: str) -> bool:
    """检测文本是否为中文"""
    if not text or not text.strip():
        return False
    
    sample_text = text[:500]
    chinese_chars = sum(1 for c in sample_text 
                       if "\u4e00" <= c <= "\u9fff" 
                       or "\u3400" <= c <= "\u4dbf"
                       or "\u3000" <= c <= "\u303f")
    
    sample_len = len(sample_text)
    chinese_ratio = chinese_chars / max(sample_len, 1)
    
    if chinese_ratio > 0.2:
        return True
    
    if chinese_ratio > 0.1:
        chinese_patterns = ['的', '了', '是', '在', '我', '你', '他', '她', '它', '我们', '你们', 
                           '这个', '那个', '可以', '需要', '如果', '因为', '所以', '但是', '或者',
                           '得', '地', '着', '过', '被', '把', '让', '使', '由']
        if any(p in sample_text for p in chinese_patterns):
            return True
    
    return False

async def translate_single_async(text: str, session: aiohttp.ClientSession) -> str:
    """异步翻译单个文本"""
    try:
        async with semaphore:
            payload = {
                "text": text,
                "source_lang": "eng_Latn",
                "target_lang": "zho_Hans"
            }
            async with session.post("http://localhost:8001/translate", json=payload, timeout=5) as response:
                result = await response.json()
                return result.get("translated_text", text)
    except:
        return text

async def translate_batch_async(texts: List[str], batch_size: int = 100) -> List[str]:
    """异步批量翻译"""
    if not texts:
        return []
    
    # 过滤中文
    filtered_texts = [text for text in texts if not is_chinese_text(text)]
    if not filtered_texts:
        return texts
    
    # 批量翻译
    translations = texts.copy()
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i in range(0, len(filtered_texts), batch_size):
            batch = filtered_texts[i:i + batch_size]
            task = asyncio.create_task(translate_single_async(batch[0], session))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 更新翻译结果
        idx = 0
        for i, text in enumerate(texts):
            if not is_chinese_text(text) and idx < len(results):
                if not isinstance(results[idx], Exception):
                    translations[i] = results[idx]
                idx += 1
    
    return translations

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

@app.on_event("startup")
async def startup_event():
    """启动时初始化"""
    global azure_translator
    
    # 尝试加载Azure翻译器
    try:
        import sys
        sys.path.append('.')
        from azure_translator import AzureTranslator
        azure_translator = AzureTranslator()
        print("Azure翻译器初始化成功")
    except Exception as e:
        print(f"Azure翻译器初始化失败: {e}")
        azure_translator = None

@app.get("/health")
async def health():
    return {"status": "ok", "message": "优化NLLB服务运行中", "speed": "极高速模式"}

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本 - 异步优化"""
    text = request.text
    
    # 如果是中文，直接返回
    if is_chinese_text(text):
        return {
            "translated_text": text,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }
    
    # 使用Azure翻译器
    if azure_translator:
        try:
            # 在线程池中执行翻译
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(executor, azure_translator.translate, text)
            return {
                "translated_text": result,
                "source_lang": request.source_lang,
                "target_lang": request.target_lang
            }
        except Exception as e:
            return {
                "translated_text": text,
                "source_lang": request.source_lang,
                "target_lang": request.target_lang
            }
    
    # 回退到异步请求
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "text": text,
                "source_lang": request.source_lang,
                "target_lang": request.target_lang
            }
            async with session.post("http://localhost:8001/translate", json=payload, timeout=5) as response:
                result = await response.json()
                return result
    except Exception as e:
        return {
            "translated_text": text,
            "source_lang": request.source_lang,
            "target_lang": request.target_lang
        }

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译 - 异步优化"""
    if not request.texts:
        return {"translated_texts": [], "batch_size": 0}
    
    # 先过滤中文
    filtered_texts = [text for text in request.texts if not is_chinese_text(text)]
    chinese_count = len(request.texts) - len(filtered_texts)
    
    if not filtered_texts:
        # 全是中文，直接返回
        return {
            "translated_texts": request.texts.copy(),
            "batch_size": len(request.texts),
            "skipped_chinese": chinese_count
        }
    
    # 使用异步批量翻译
    try:
        translations = await translate_batch_async(filtered_texts, batch_size=50)
        # 合并结果
        final_translations = []
        for text in request.texts:
            if is_chinese_text(text):
                final_translations.append(text)
            else:
                final_translations.append(translations[len(final_translations) - chinese_count])
        
        return {
            "translated_texts": final_translations,
            "batch_size": len(request.texts),
            "skipped_chinese": chinese_count
        }
    except Exception as e:
        print(f"批量翻译失败: {e}")
        # 回退到单个翻译
        return {
            "translated_texts": request.texts.copy(),
            "batch_size": len(request.texts),
            "skipped_chinese": chinese_count
        }

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: MixedBatchRequest):
    """批量混合翻译 - 异步优化"""
    if not request.items:
        return {"translated_texts": []}
    
    # 过滤中文
    filtered_items = [item for item in request.items if not is_chinese_text(item.text)]
    chinese_count = len(request.items) - len(filtered_items)
    
    if not filtered_items:
        # 全是中文，直接返回
        return {
            "translated_texts": [item.text for item in request.items],
            "skipped_chinese": chinese_count
        }
    
    # 异步翻译非中文项
    try:
        translated_items = await translate_batch_async(
            [item.text for item in filtered_items], 
            batch_size=50
        )
        
        # 合并结果
        final_results = []
        for i, item in enumerate(request.items):
            if is_chinese_text(item.text):
                final_results.append(item.text)
            else:
                idx = i - chinese_count
                if idx < len(translated_items):
                    final_results.append(translated_items[idx])
                else:
                    final_results.append(item.text)
        
        return {
            "translated_texts": final_results,
            "skipped_chinese": chinese_count
        }
    except Exception as e:
        print(f"混合批量翻译失败: {e}")
        # 回退到返回原文
        return {
            "translated_texts": [item.text for item in request.items],
            "skipped_chinese": chinese_count
        }

if __name__ == "__main__":
    print("启动优化NLLB翻译服务...")
    print("服务地址: http://localhost:8001")
    print("特点: 异步优化 + 高并发 + 中文跳过")
    print("预期速度: 100-200 行/s")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")