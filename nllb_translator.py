"""
NLLB 翻译器 (Docker API)
使用远端或本地启动的 Docker FastAPI 接口进行翻译，替代原本开销巨大的本地推理。
"""
import requests
import json
import re
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 常见语言的NLLB语言代码
LANGUAGES = {
    'zh': 'zho_Hans',      # 中文（简体）
    'en': 'eng_Latn',      # 英文
    'es': 'spa_Latn',      # 西班牙语
    'fr': 'fra_Latn',      # 法语
    'de': 'deu_Latn',      # 德语
    'ja': 'jpn_Jpan',      # 日语
    'ko': 'kor_Hang',      # 韩语
    'ru': 'rus_Cyrl',      # 俄语
    'pt': 'por_Latn',      # 葡萄牙语
    'it': 'ita_Latn',      # 意大利语
    'ar': 'ara_Arab',      # 阿拉伯语
    'hi': 'hin_Deva',      # 印地语
    'th': 'tha_Thai',      # 泰语
    'vi': 'vie_Latn',      # 越南语
    'nl': 'nld_Latn',      # 荷兰语
    'sv': 'swe_Latn',      # 瑞典语
    'da': 'dan_Latn',      # 丹麦语
    'no': 'nob_Latn',      # 挪威语
    'fi': 'fin_Latn',      # 芬兰语
    'pl': 'pol_Latn',      # 波兰语
    'tr': 'tur_Latn',      # 土耳其语
}

DEFAULT_API_URL = "http://localhost:8001"
SRC_LANG = "eng_Latn"
TGT_LANG = "zho_Hans"

# API 限制：/translate/batch 最多 64 条，/translate/batch-mixed 最多 128 条
BATCH_LIMIT = 64
MIXED_BATCH_LIMIT = 128


class NLLBTranslator:
    def __init__(self, api_url=DEFAULT_API_URL, src_lang=SRC_LANG, tgt_lang=TGT_LANG):
        self.api_url = api_url.rstrip("/")
        self.src_lang = src_lang
        self.tgt_lang = tgt_lang
        
        # 中文检测正则表达式
        self.chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
        
        # 创建高性能连接池的session，重用TCP连接
        self.session = requests.Session()
        retry_strategy = Retry(
            total=1,  # 减少重试次数提高速度
            backoff_factor=0.01,  # 大幅减少延迟
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=100,  # 大幅增加连接数
            pool_maxsize=1000,  # 大幅增加最大连接数
            pool_block=False
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        print(f"初始化 NLLB API 客户端，接口地址: {self.api_url}")
        
    def __del__(self):
        if hasattr(self, 'session'):
            self.session.close()
    
    def check_health(self) -> bool:
        """检查翻译接口是否存活。"""
        try:
            res = self.session.get(f"{self.api_url}/health", timeout=5)
            # 只要是 200 就是健康的
            return res.status_code == 200
        except Exception:
            return False

    def is_chinese_text(self, text: str) -> bool:
        """检测文本是否包含中文"""
        if not text or not text.strip():
            return False
        
        # 检查是否包含中文字符
        if self.chinese_pattern.search(text):
            return True
        
        # 如果文本主要是英文字符，可能不是中文
        if len(text.strip()) < 10:
            return False
            
        # 简单的语言检测规则
        chinese_chars = len(self.chinese_pattern.findall(text))
        total_chars = len([c for c in text if c.strip()])
        
        if total_chars == 0:
            return False
            
        # 如果中文字符占比超过30%，认为是中文
        return (chinese_chars / total_chars) > 0.3

    def detect_language(self, text: str) -> str:
        """检测文本语言，返回语言代码"""
        if not text or not text.strip():
            return 'en'  # 默认英文
        
        text = text.strip()
        
        # 检查日语（平假名、片假名优先，因为日语也包含汉字）
        japanese_hiragana = sum(1 for c in text if '\u3040' <= c <= '\u309f')
        japanese_katakana = sum(1 for c in text if '\u30a0' <= c <= '\u30ff')
        
        # 如果有平假名或片假名，认为是日语
        if japanese_hiragana > 0 or japanese_katakana > 0:
            return 'ja'
        
        # 检查韩语（Hangul字符）
        korean_chars = sum(1 for c in text if '\uac00' <= c <= '\ud7af')
        if korean_chars > 0:
            return 'ko'
        
        # 检查中文（必须有足够的中文字符，排除日语和韩语的影响）
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        total_chars = len([c for c in text if c.strip()])
        
        if total_chars > 0 and chinese_chars / total_chars > 0.3:
            return 'zh'
        
        # 检查俄语（Cyrillic字符）
        russian_chars = sum(1 for c in text if '\u0400' <= c <= '\u04ff')
        if russian_chars > 0:
            return 'ru'
        
        # 检查阿拉伯语
        arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06ff' or '\u0750' <= c <= '\u077f' or '\u08a0' <= c <= '\u08ff')
        if arabic_chars > 0:
            return 'ar'
        
        # 检查印地语（Devanagari）
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097f')
        if hindi_chars > 0:
            return 'hi'
        
        # 检查泰语
        thai_chars = sum(1 for c in text if '\u0e00' <= c <= '\u0e7f')
        if thai_chars > 0:
            return 'th'
        
        # 检查越南语（带声调的拉丁字母，需要更多越南语特征）
        vietnamese_chars = sum(1 for c in text if 'àáạảãâầấậẩẫăằắặẳđèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳỵỷỹđ'.count(c) > 0)
        if vietnamese_chars >= 2:  # 至少需要2个越南语特征字符
            return 'vi'
        
        # 检查西班牙语（带重音符号的拉丁字母）
        spanish_chars = sum(1 for c in text if 'áéíóúñü'.count(c) > 0)
        if spanish_chars >= 2:  # 至少需要2个西班牙语特征字符
            return 'es'
        
        # 检查法语（带重音符号的拉丁字母）
        french_chars = sum(1 for c in text if 'àâäçéèêëïîôùûüÿñœ'.count(c) > 0)
        if french_chars >= 2:  # 至少需要2个法语特征字符
            return 'fr'
        
        # 默认返回英文（大部分情况都是英文）
        return 'en'

    def needs_translation(self, text: str) -> bool:
        """检查文本是否需要翻译（如果不是中文）"""
        return not self.is_chinese_text(text)

    def auto_translate_text(self, text: str) -> str:
        """自动检测语言并翻译成中文"""
        if not text or not text.strip():
            return ""
        
        # 如果已经是中文，直接返回
        if self.is_chinese_text(text):
            return text
        
        # 检测源语言
        src_lang_code = self.detect_language(text)
        src_lang = LANGUAGES.get(src_lang_code, 'eng_Latn')  # 默认英文
        
        # 如果源语言已经是目标语言（中文），直接返回
        if src_lang_code == 'zh':
            return text
        
        url = f"{self.api_url}/translate"
        payload = {
            "text": text,
            "source_lang": src_lang,
            "target_lang": self.tgt_lang
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # 兼容不同可能的返回字段名称
            if isinstance(data, dict):
                return data.get("translated_text", data.get("translatedText", data.get("text", "")))
            elif isinstance(data, str):
                return data
            return str(data)
        except Exception as e:
            print(f"翻译失败: {e}")
            return text

    def translate(self, text: str) -> str:
        """翻译单条文本。调取 /translate 接口。"""
        if not text or not text.strip():
            return ""

        # 如果已经是中文，直接返回
        if self.is_chinese_text(text):
            return text

        url = f"{self.api_url}/translate"
        payload = {
            "text": text,
            "source_lang": self.src_lang,
            "target_lang": self.tgt_lang
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # 兼容不同可能的返回字段名称
            if isinstance(data, dict):
                return data.get("translated_text", data.get("translatedText", data.get("text", "")))
            elif isinstance(data, str):
                return data
            return str(data)
        except Exception as e:
            print(f"翻译失败: {e}")
            return text

    def translate_batch(self, texts: list, batch_size: int = BATCH_LIMIT) -> list:
        """批量翻译。自动处理分片以符合 API 限制。支持多语言自动检测和翻译。"""
        if not texts:
            return []
        
        # 过滤掉已经是中文的文本，提高效率
        filtered_texts = []
        chinese_indices = []  # 记录中文文本的索引
        source_langs = []     # 记录源语言
        
        for i, text in enumerate(texts):
            if self.is_chinese_text(text):
                chinese_indices.append(i)
            else:
                filtered_texts.append(text)
                # 检测源语言
                src_lang_code = self.detect_language(text)
                src_lang = LANGUAGES.get(src_lang_code, 'eng_Latn')
                source_langs.append(src_lang)
        
        if not filtered_texts:
            # 如果所有文本都是中文，直接返回原文
            return texts
        
        # 强制不能超过 API 允许的最大限制
        real_batch_size = min(batch_size, BATCH_LIMIT)
        url = f"{self.api_url}/translate/batch"
        results = [""] * len(texts)  # 初始化结果列表
        
        # 翻译非中文文本
        translated_batch = []
        batch_index = 0
        
        for i in range(0, len(filtered_texts), real_batch_size):
            batch = filtered_texts[i:i + real_batch_size]
            batch_src_langs = source_langs[i:i + real_batch_size]
            
            # 使用统一的源语言（第一个文本的语言）
            # 或者使用英文作为默认语言（因为大部分可能是英文）
            first_src_lang = batch_src_langs[0] if batch_src_langs else self.src_lang
            
            payload = {
                "texts": batch,
                "source_lang": first_src_lang,
                "target_lang": self.tgt_lang
            }
            try:
                response = self.session.post(url, json=payload, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if isinstance(data, dict):
                    batch_translated = data.get("translated_texts", data.get("results", batch))
                    translated_batch.extend(batch_translated)
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            translated_batch.append(item.get("translated_text", item.get("text", "")))
                        else:
                            translated_batch.append(str(item))
                else:
                    translated_batch.extend(batch)
            except Exception as e:
                print(f"API 批量翻译异常: {e}")
                translated_batch.extend(batch)
        
        # 将翻译结果和中文原文合并到正确位置
        translated_idx = 0
        for i, text in enumerate(texts):
            if i in chinese_indices:
                results[i] = text  # 中文原文
            else:
                results[i] = translated_batch[translated_idx]
                translated_idx += 1
        
        return results

    def auto_translate_batch(self, texts: list, batch_size: int = BATCH_LIMIT) -> list:
        """智能批量翻译：自动检测语言，只翻译非中文文本"""
        if not texts:
            return []
        
        # 首先过滤中文文本
        filtered_texts = []
        chinese_indices = []
        
        for i, text in enumerate(texts):
            if self.is_chinese_text(text):
                chinese_indices.append(i)
            else:
                filtered_texts.append(text)
        
        if not filtered_texts:
            # 如果所有文本都是中文，直接返回原文
            return texts
        
        # 翻译非中文文本
        translated_results = self.translate_batch(filtered_texts, batch_size)
        
        # 合并结果
        final_results = []
        translated_idx = 0
        
        for i, text in enumerate(texts):
            if i in chinese_indices:
                final_results.append(text)  # 中文原文
            else:
                final_results.append(translated_results[translated_idx])
                translated_idx += 1
        
        return final_results

    def translate_mixed_batch(self, items: list, batch_size: int = MIXED_BATCH_LIMIT) -> list:
        """多语言批量翻译。自动处理分片以符合 API 限制。
        items 参数需为字典列表: [{"text": "...", "source_lang": "...", "target_lang": "..."}]
        """
        if not items:
            return []
            
        real_batch_size = min(batch_size, MIXED_BATCH_LIMIT)
        url = f"{self.api_url}/translate/batch-mixed"
        results = []
        
        for i in range(0, len(items), real_batch_size):
            batch = items[i:i + real_batch_size]
            payload = {"items": batch}
            try:
                response = self.session.post(url, json=payload, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if isinstance(data, dict):
                    res_list = data.get("translated_texts", data.get("results", batch))
                    results.extend(res_list)
                elif isinstance(data, list):
                    results.extend(data)
                else:
                    results.extend(batch)
            except Exception as e:
                print(f"API 混合批量翻译异常: {e}")
                results.extend(batch)
        return results
