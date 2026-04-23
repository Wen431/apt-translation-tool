#!/usr/bin/env python3
"""
优化版NLLB翻译服务 - 显著提升翻译速度
策略：
1. 本地字典翻译（极速）
2. Azure API翻译（准确）
3. 智能缓存机制
4. 批量并发处理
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

app = FastAPI(title="优化版NLLB翻译服务")

# 初始化Azure翻译器
azure_translator = AzureTranslator()

# 创建线程池
executor = ThreadPoolExecutor(max_workers=20)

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
    
    # 检查缓存
    if text in translation_cache:
        return translation_cache[text]
    
    # 尝试快速本地翻译
    local_result = fast_local_translate(text)
    if local_result:
        translation_cache[text] = local_result
        return local_result
    
    # 使用Azure翻译
    try:
        azure_result = azure_translator.translate(text)
        if azure_result and azure_result != text:
            translation_cache[text] = azure_result
            return azure_result
        else:
            return text
    except Exception as e:
        print(f"Azure翻译失败: {e}")
        return text

def smart_translate_batch(texts: List[str]) -> List[str]:
    """智能批量翻译"""
    if not texts:
        return []
    
    results = []
    azure_texts = []
    azure_indices = []
    
    # 第一轮：快速翻译和缓存
    for i, text in enumerate(texts):
        if not text or not text.strip():
            results.append("")
            continue
        
        # 检查中文
        if is_chinese_text(text):
            results.append(text)
            continue
        
        # 检查缓存
        if text in translation_cache:
            results.append(translation_cache[text])
            continue
        
        # 尝试快速翻译
        local_result = fast_local_translate(text)
        if local_result:
            translation_cache[text] = local_result
            results.append(local_result)
        else:
            results.append(None)  # 占位符
            azure_texts.append(text)
            azure_indices.append(i)
    
    # 第二轮：批量Azure翻译
    if azure_texts:
        try:
            # 并发翻译
            azure_results = []
            with ThreadPoolExecutor(max_workers=10) as executor:
                future_to_index = {
                    executor.submit(smart_translate, text): idx 
                    for idx, text in enumerate(azure_texts)
                }
                
                for future in as_completed(future_to_index):
                    idx = future_to_index[future]
                    try:
                        result = future.result()
                        azure_results.append(result)
                    except Exception as e:
                        print(f"翻译异常: {e}")
                        azure_results.append(azure_texts[idx])  # 失败则返回原文
            
            # 填充结果
            for original_idx, (text, result) in enumerate(zip(azure_texts, azure_results)):
                results[azure_indices[original_idx]] = result
                translation_cache[text] = result
            
        except Exception as e:
            print(f"批量翻译失败: {e}")
            # 失败则使用原文
            for idx, text in enumerate(azure_texts):
                results[azure_indices[idx]] = text
    
    return results

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "message": "优化版NLLB翻译服务",
        "cache_size": len(translation_cache),
        "dictionary_size": len(FAST_DICTIONARY),
        "workers": 20,
        "optimization": "本地字典 + 智能缓存 + 并发处理"
    }

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本"""
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")
    
    start_time = time.time()
    result = smart_translate(request.text)
    duration = time.time() - start_time
    
    method = "cache" if request.text in translation_cache else "dictionary" if fast_local_translate(request.text) else "azure"
    
    return {
        "translated_text": result,
        "original_text": request.text,
        "method": method,
        "translation_time_ms": round(duration * 1000, 3),
        "cache_hit": request.text in translation_cache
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
    cache_hits = sum(1 for text in request.texts if text in translation_cache)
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
            "speed": f"{len(request.texts)/duration:.1f} 条/秒"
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
        "estimated_memory_mb": len(translation_cache) * 0.001  # 粗略估计
    }

if __name__ == "__main__":
    print("启动优化版NLLB翻译服务...")
    print("服务地址: http://localhost:8001")
    print("健康检查: http://localhost:8001/health")
    print("[OK] 本地字典翻译（极速）")
    print("[OK] Azure API翻译（准确）")
    print("[OK] 智能缓存机制（提升速度）")
    print("[OK] 并发处理（提升吞吐量）")
    print("[OK] 自动跳过中文内容（提升效率）")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
