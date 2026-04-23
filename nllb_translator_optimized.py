"""
优化版 NLLB 翻译器 - 支持高并发请求
针对超高速翻译 (4000-5000 行/s) 优化
"""
import requests
import json
import re
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from concurrent.futures import ThreadPoolExecutor
import threading

LANGUAGES = {
    'zh': 'zho_Hans', 'en': 'eng_Latn', 'es': 'spa_Latn', 'fr': 'fra_Latn',
    'de': 'deu_Latn', 'ja': 'jpn_Jpan', 'ko': 'kor_Hang', 'ru': 'rus_Cyrl',
    'pt': 'por_Latn', 'it': 'ita_Latn', 'ar': 'ara_Arab', 'hi': 'hin_Deva',
    'th': 'tha_Thai', 'vi': 'vie_Latn', 'nl': 'nld_Latn', 'sv': 'swe_Latn',
    'da': 'dan_Latn', 'no': 'nob_Latn', 'fi': 'fin_Latn', 'pl': 'pol_Latn',
    'tr': 'tur_Latn',
}

DEFAULT_API_URL = "http://localhost:8001"
SRC_LANG = "eng_Latn"
TGT_LANG = "zho_Hans"

BATCH_LIMIT = 64
MIXED_BATCH_LIMIT = 256


class OptimizedNLLBTranslator:
    def __init__(self, api_url=DEFAULT_API_URL, src_lang=SRC_LANG, tgt_lang=TGT_LANG, 
                 pool_size=200, max_pool_size=2000):
        self.api_url = api_url.rstrip("/")
        self.src_lang = src_lang
        self.tgt_lang = tgt_lang
        
        self.chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
        
        self.session = requests.Session()
        
        retry_strategy = Retry(
            total=2,
            backoff_factor=0.005,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=pool_size,
            pool_maxsize=max_pool_size,
            pool_block=False,
            max_retries=retry_strategy
        )
        
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        self.session.headers.update({
            'Connection': 'keep-alive',
            'Content-Type': 'application/json'
        })
        
        self._lock = threading.Lock()
        print(f"初始化优化版NLLB客户端 - 连接池: {pool_size}/{max_pool_size}")
        
    def __del__(self):
        if hasattr(self, 'session'):
            try:
                self.session.close()
            except:
                pass
    
    def check_health(self) -> bool:
        try:
            res = self.session.get(f"{self.api_url}/health", timeout=3)
            return res.status_code == 200
        except Exception:
            return False

    def is_chinese_text(self, text: str) -> bool:
        if not text or not text.strip():
            return False
        
        if self.chinese_pattern.search(text):
            return True
        
        if len(text.strip()) < 10:
            return False
            
        chinese_chars = len(self.chinese_pattern.findall(text))
        total_chars = len([c for c in text if c.strip()])
        
        if total_chars == 0:
            return False
            
        return (chinese_chars / total_chars) > 0.3

    def detect_language(self, text: str) -> str:
        if not text or not text.strip():
            return 'en'
        
        text = text.strip()
        
        japanese_hiragana = sum(1 for c in text if '\u3040' <= c <= '\u309f')
        japanese_katakana = sum(1 for c in text if '\u30a0' <= c <= '\u30ff')
        
        if japanese_hiragana > 0 or japanese_katakana > 0:
            return 'ja'
        
        korean_chars = sum(1 for c in text if '\uac00' <= c <= '\ud7af')
        if korean_chars > 0:
            return 'ko'
        
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        total_chars = len([c for c in text if c.strip()])
        
        if total_chars > 0 and chinese_chars / total_chars > 0.3:
            return 'zh'
        
        russian_chars = sum(1 for c in text if '\u0400' <= c <= '\u04ff')
        if russian_chars > 0:
            return 'ru'
        
        arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06ff' or '\u0750' <= c <= '\u077f' or '\u08a0' <= c <= '\u08ff')
        if arabic_chars > 0:
            return 'ar'
        
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097f')
        if hindi_chars > 0:
            return 'hi'
        
        thai_chars = sum(1 for c in text if '\u0e00' <= c <= '\u0e7f')
        if thai_chars > 0:
            return 'th'
        
        vietnamese_chars = sum(1 for c in text if 'àáạảãâầấậẩẫăằắặẳđèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳỵỷỹđ'.count(c) > 0)
        if vietnamese_chars >= 2:
            return 'vi'
        
        spanish_chars = sum(1 for c in text if 'áéíóúñü'.count(c) > 0)
        if spanish_chars >= 2:
            return 'es'
        
        french_chars = sum(1 for c in text if 'àâäçéèêëïîôùûüÿñœ'.count(c) > 0)
        if french_chars >= 2:
            return 'fr'
        
        return 'en'

    def translate_mixed_batch(self, items: list, batch_size: int = MIXED_BATCH_LIMIT, timeout: int = 30) -> list:
        if not items:
            return []
            
        real_batch_size = min(batch_size, MIXED_BATCH_LIMIT)
        url = f"{self.api_url}/translate/batch-mixed"
        results = []
        
        for i in range(0, len(items), real_batch_size):
            batch = items[i:i + real_batch_size]
            payload = {"items": batch}
            
            try:
                response = self.session.post(url, json=payload, timeout=timeout)
                response.raise_for_status()
                data = response.json()
                
                if isinstance(data, dict):
                    res_list = data.get("translated_texts", data.get("results", batch))
                    results.extend(res_list)
                elif isinstance(data, list):
                    results.extend(data)
                else:
                    results.extend([item.get("text", "") for item in batch])
                    
            except requests.exceptions.Timeout:
                results.extend([item.get("text", "") for item in batch])
            except Exception as e:
                results.extend([item.get("text", "") for item in batch])
        
        return results
    
    def parallel_translate_mixed_batch(self, items_list: list, max_workers: int = 8, timeout: int = 30) -> list:
        if not items_list:
            return []
        
        def translate_single_batch(items):
            return self.translate_mixed_batch(items, timeout=timeout)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(translate_single_batch, items) for items in items_list]
            results = []
            
            for future in as_completed(futures):
                try:
                    results.extend(future.result())
                except Exception as e:
                    results.extend([])
            
            return results
