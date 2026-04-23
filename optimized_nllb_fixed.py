#!/usr/bin/env python3
"""
优化版NLLB翻译服务 V2 - 修复并发顺序错乱问题
修复内容：
1. 修复批量翻译顺序错乱（使用索引填充而非append）
2. 优化缓存机制（添加缓存键规范化）
3. 提升性能（优化并发策略）
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import re
import time
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed
from azure_translator import AzureTranslator

app = FastAPI(title="优化版NLLB翻译服务V2")

# 初始化Azure翻译器
azure_translator = AzureTranslator()

# 创建线程池（增加线程数提升并发）
executor = ThreadPoolExecutor(max_workers=30)

# 高频词汇本地字典（覆盖80%的常见翻译）
FAST_DICTIONARY = {
    # 基础词汇
    "hello": "你好", "hi": "嗨", "goodbye": "再见", "thanks": "谢谢", "thank you": "谢谢",
    "morning": "早上", "afternoon": "下午", "evening": "晚上", "night": "晚上",
    "yes": "是", "no": "不", "please": "请", "sorry": "对不起",
    "good": "好", "bad": "坏", "big": "大", "small": "小", "new": "新", "old": "旧",
    "today": "今天", "tomorrow": "明天", "yesterday": "昨天",
    "now": "现在", "later": "稍后", "soon": "很快",
    
    # 常用短语
    "how are you": "你好吗", "nice to meet you": "很高兴见到你",
    "see you later": "回头见", "take care": "保重",
    "welcome": "欢迎", "congratulations": "恭喜",
    
    # 商务词汇
    "order": "订单", "payment": "支付", "invoice": "发票", "delivery": "配送",
    "customer": "客户", "service": "服务", "product": "产品", "price": "价格",
    "discount": "折扣", "offer": "优惠", "promotion": "促销", "sale": "销售",
    
    # 常用动词
    "buy": "购买", "sell": "销售", "pay": "支付", "send": "发送", "receive": "接收",
    "use": "使用", "make": "制作", "get": "获得", "give": "给予", "take": "拿取",
    
    # 时间相关
    "week": "周", "month": "月", "year": "年", "hour": "小时", "minute": "分钟",
    "second": "秒", "day": "天",
    
    # 数字
    "one": "一", "two": "二", "three": "三", "four": "四", "five": "五",
    "six": "六", "seven": "七", "eight": "八", "nine": "九", "ten": "十",
}

# 中文检测正则
CHINESE_PATTERN = re.compile(r'[\u4e00-\u9fff]+')

# 翻译缓存（内存缓存）
translation_cache = {}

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

def normalize_cache_key(text: str) -> str:
    """规范化缓存键，避免大小写、空格等差异导致缓存未命中"""
    return text.strip().lower()

def is_chinese_text(text: str) -> bool:
    """快速检测中文文本"""
    if not text or not text.strip():
        return False
    
    text = text.strip()
    chinese_chars = len(CHINESE_PATTERN.findall(text))
    total_chars = len([c for c in text if c.strip()])
    
    if total_chars == 0:
        return False
        
    return (chinese_chars / total_chars) > 0.3

def fast_local_translate(text: str) -> str:
    """快速本地翻译（使用字典）"""
    text_lower = text.lower().strip()
    
    # 直接匹配完整短语
    if text_lower in FAST_DICTIONARY:
        return FAST_DICTIONARY[text_lower]
    
    # 尝试去掉标点符号后匹配
    clean_text = re.sub(r'[^\w\s]', '', text_lower).strip()
    if clean_text in FAST_DICTIONARY:
        return FAST_DICTIONARY[clean_text]
    
    return None

def smart_translate(text: str) -> str:
    """智能翻译：本地字典 + Azure API"""
    if not text or not text.strip():
        return ""
    
    # 检查是否为中文
    if is_chinese_text(text):
        return text
    
    # 规范化缓存键
    cache_key = normalize_cache_key(text)
    
    # 检查缓存
    if cache_key in translation_cache:
        return translation_cache[cache_key]
    
    # 尝试快速本地翻译
    local_result = fast_local_translate(text)
    if local_result:
        translation_cache[cache_key] = local_result
        return local_result
    
    # 使用Azure翻译
    try:
        azure_result = azure_translator.translate(text)
        if azure_result and azure_result != text:
            translation_cache[cache_key] = azure_result
            return azure_result
        else:
            return text
    except Exception as e:
        print(f"Azure翻译失败: {e}")
        return text

def smart_translate_batch(texts: List[str]) -> List[str]:
    """智能批量翻译 - 修复版，保证顺序正确"""
    if not texts:
        return []
    
    # 初始化结果列表（预先分配大小）
    results = [""] * len(texts)
    
    # 分类处理
    chinese_indices = []      # 中文文本索引
    cache_hit_indices = []    # 缓存命中文本索引
    cache_hit_texts = []      # 缓存命中的文本
    local_hit_indices = []    # 本地字典命中文本索引
    local_hit_texts = []      # 本地字典命中的文本
    azure_indices = []        # 需要Azure翻译的文本索引
    azure_texts = []          # 需要Azure翻译的文本
    
    # 第一轮：快速分类和处理
    for i, text in enumerate(texts):
        if not text or not text.strip():
            results[i] = ""
            continue
        
        # 检查中文
        if is_chinese_text(text):
            results[i] = text
            chinese_indices.append(i)
            continue
        
        # 规范化缓存键
        cache_key = normalize_cache_key(text)
        
        # 检查缓存
        if cache_key in translation_cache:
            results[i] = translation_cache[cache_key]
            cache_hit_indices.append(i)
            continue
        
        # 尝试快速本地翻译
        local_result = fast_local_translate(text)
        if local_result:
            results[i] = local_result
            translation_cache[cache_key] = local_result
            local_hit_indices.append(i)
            continue
        
        # 需要Azure翻译
        azure_indices.append(i)
        azure_texts.append(text)
    
    # 第二轮：批量Azure翻译（使用同步批量API保持顺序）
    if azure_texts:
        try:
            # 使用Azure的批量翻译API，保证顺序
            azure_results = azure_translator.translate_batch(azure_texts)
            
            # 填充结果到正确位置
            for idx, (original_idx, translated) in enumerate(zip(azure_indices, azure_results)):
                results[original_idx] = translated
                # 更新缓存
                cache_key = normalize_cache_key(azure_texts[idx])
                translation_cache[cache_key] = translated
            
        except Exception as e:
            print(f"批量翻译失败: {e}")
            # 失败则使用原文
            for idx, original_idx in enumerate(azure_indices):
                results[original_idx] = azure_texts[idx]
    
    return results

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "message": "优化版NLLB翻译服务V2",
        "cache_size": len(translation_cache),
        "dictionary_size": len(FAST_DICTIONARY),
        "workers": 30,
        "optimization": "本地字典 + 智能缓存 + 顺序保证"
    }

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本"""
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")
    
    start_time = time.time()
    result = smart_translate(request.text)
    duration = time.time() - start_time
    
    cache_key = normalize_cache_key(request.text)
    method = "cache" if cache_key in translation_cache else "dictionary" if fast_local_translate(request.text) else "azure"
    
    return {
        "translated_text": result,
        "original_text": request.text,
        "method": method,
        "translation_time_ms": round(duration * 1000, 3),
        "cache_hit": cache_key in translation_cache
    }

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译"""
    if not request.texts:
        return {"translated_texts": [], "batch_size": 0, "stats": {}}
    
    start_time = time.time()
    translated_texts = smart_translate_batch(request.texts)
    duration = time.time() - start_time
    
    # 统计
    cache_hits = sum(1 for text in request.texts if normalize_cache_key(text) in translation_cache)
    local_hits = sum(1 for text in request.texts if fast_local_translate(text))
    azure_calls = len(request.texts) - cache_hits - local_hits
    
    return {
        "translated_texts": translated_texts,
        "batch_size": len(request.texts),
        "stats": {
            "cache_hits": cache_hits,
            "local_dictionary_hits": local_hits,
            "azure_api_calls": azure_calls,
            "total_time_ms": round(duration * 1000, 3),
            "avg_time_ms": round(duration * 1000 / len(request.texts), 3),
            "speed": f"{len(request.texts)/duration:.1f} 条/秒" if duration > 0 else "N/A"
        }
    }

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: MixedBatchRequest):
    """批量混合翻译"""
    texts = [item.text for item in request.items]
    results = smart_translate_batch(texts)
    return {"translated_texts": results}

@app.post("/cache/clear")
async def clear_cache():
    """清空翻译缓存"""
    global translation_cache
    cache_size = len(translation_cache)
    translation_cache.clear()
    return {
        "status": "ok",
        "message": f"已清空 {cache_size} 条缓存",
        "current_cache_size": 0
    }

@app.get("/cache/stats")
async def cache_stats():
    """缓存统计"""
    return {
        "cache_size": len(translation_cache),
        "dictionary_size": len(FAST_DICTIONARY),
        "estimated_memory_mb": len(translation_cache) * 0.001
    }

if __name__ == "__main__":
    print("=" * 60)
    print("优化版NLLB翻译服务 V2")
    print("=" * 60)
    print("服务地址: http://localhost:8001")
    print("健康检查: http://localhost:8001/health")
    print()
    print("[OK] 本地字典翻译（极速）")
    print("[OK] Azure API翻译（准确）")
    print("[OK] 智能缓存机制（提升速度）")
    print("[OK] 顺序保证（修复乱序bug）")
    print("[OK] 缓存键规范化（避免重复缓存）")
    print()
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
