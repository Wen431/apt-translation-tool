import os
import time
import json
import requests
import urllib3
import threading
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

# 加载 .env 环境变量
load_dotenv()

# 禁用 InsecureRequestWarning 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def load_config_from_file(filename="key.txt"):
    """从本地文件读取配置。智能识别 Endpoint, Key 和 Deployment。"""
    # ... (与之前一致，仅作为 .env 不存在时的备选)
    cfg = {"key": None, "endpoint": None, "deployment": None}
    if not os.path.exists(filename):
        return cfg
        
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"): continue
                
                if line.startswith("http"):
                    cfg["endpoint"] = line.rstrip('/')
                elif any(m in line.lower() for m in ["gpt-4", "gpt-3.5"]):
                    cfg["deployment"] = line
                elif len(line) > 20:  # 长度超过20通常是 Key
                    cfg["key"] = line
    except Exception as e:
        print(f"⚠️  读取 {filename} 失败: {e}")
    return cfg

# 优先从环境变量加载，如果不存在则尝试 key.txt
_file_cfg = {} if os.environ.get("AZURE_OPENAI_KEY") else load_config_from_file()

ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT") or _file_cfg.get("endpoint") or "https://api.oaiproxy.com"
API_KEY = os.environ.get("AZURE_OPENAI_KEY") or _file_cfg.get("key") or ""
DEPLOYMENT = os.environ.get("AZURE_OPENAI_DEPLOYMENT") or _file_cfg.get("deployment") or "gpt-4o-mini"
API_VERSION = "2024-08-01-preview"

# 并发与限流
MAX_WORKERS = int(os.environ.get("AZURE_MAX_WORKERS", 50))
RPM_LIMIT = int(os.environ.get("AZURE_RPM_LIMIT", 5000))
RETRY_MAX = 3        # 重试次数


class AzureTranslator:
    def __init__(self, endpoint=None, api_key=None, deployment=None):
        self.endpoint = (endpoint or ENDPOINT).rstrip('/')
        self.api_key = api_key or API_KEY
        self.deployment = deployment or DEPLOYMENT
        self._request_count = 0
        self._window_start = time.time()
        self._lock = threading.Lock()  # 确保 RPM 限流在多线程下依然生效

        if not self.endpoint or not self.api_key:
            # 不再在初始化时 raise，而是发出警告，避免程序直接闪退
            print("⚠️  Azure 配置缺失！请检查环境变量或 key.txt")
        else:
            print(f"[成功] Azure OpenAI 已配置: {self.deployment} @ {self.endpoint} (并发并发数: {MAX_WORKERS})")

    def check_health(self) -> bool:
        """检查翻译接口是否可用。"""
        if not self.endpoint or not self.api_key:
            return False
        try:
            # 发送一个极其简单的测试请求
            res = self.chat("Say OK", "Hello", max_tokens=5)
            return "OK" in res or len(res) > 0
        except:
            return False

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.1, max_tokens: int = 4096) -> str:
        """通用聊天接口，支持自定义 system prompt。"""
        if not user_prompt or not user_prompt.strip():
            return ""

        if not self.endpoint or not self.api_key:
            return "[配置错误: 缺失 Endpoint 或 Key]"

        self._rate_limit()

        url = (f"{self.endpoint}/openai/deployments/{self.deployment}"
               f"/chat/completions?api-version={API_VERSION}")

        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }

        for attempt in range(RETRY_MAX):
            try:
                # 使用 requests 库，自动处理 SSL 证书和 JSON
                resp = requests.post(url, json=payload, headers=headers, timeout=60, verify=False)
                
                if resp.status_code == 200:
                    result = resp.json()
                    choices = result.get("choices", [])
                    if choices:
                        msg = choices[0].get("message", {})
                        content = msg.get("content", "")
                        if content:
                            return content.strip()
                        
                        # 响应内容被拦截
                        reason = choices[0].get("finish_reason", "unknown")
                        if reason == "content_filter":
                            print(f"  ⚠️  响应内容被 Azure 过滤")
                            return "[Azure内容过滤]"
                        return ""
                    return "[响应格式异常: choices为空]"
                elif resp.status_code == 400:
                    # 输入文本被拦截
                    try:
                        err_json = resp.json()
                        err_msg = err_json.get("error", {}).get("message", "")
                        if "content management policy" in err_msg:
                            print(f"  ⚠️  输入文本被 Azure 拦截(400)")
                            return "[输入被屏蔽]"
                    except:
                        pass
                    print(f"  ❌ HTTP 错误 400: {resp.text[:200]}")
                    return "[HTTP 400]"
                elif resp.status_code == 429:
                    wait = 2 ** (attempt + 1)
                    print(f"  ⚠️ 速率限制 (429)，等待 {wait}s 后重试...")
                    time.sleep(wait)
                else:
                    err_msg = resp.text[:200]
                    print(f"  ❌ HTTP 错误 {resp.status_code}: {err_msg}")
                    if attempt == RETRY_MAX - 1:
                        return f"[HTTP {resp.status_code}]"
            except Exception as e:
                print(f"  ❌ 网络请求异常 (尝试 {attempt+1}/{RETRY_MAX}): {type(e).__name__}: {e}")
                if attempt < RETRY_MAX - 1:
                    time.sleep(1)
                else:
                    return f"[请求失败: {e}]"

        return "[所有尝试均失败]"

    def translate(self, text: str) -> str:
        """翻译单条文本为中文（用于旧接口兼容）。"""
        return self.chat(
            "You are a translator. Translate the following text to Simplified Chinese. Output ONLY the translation, no explanations.",
            text
        )

    def _is_chinese_text(self, text: str) -> bool:
        """检测文本是否为中文，提升翻译效率"""
        if not text or not text.strip():
            return False
        
        # 检查前500个字符
        sample_text = text[:500]
        if not sample_text:
            return False
        
        # 中文字符范围检测
        chinese_chars = sum(1 for c in sample_text 
                           if "\u4e00" <= c <= "\u9fff" 
                           or "\u3400" <= c <= "\u4dbf"
                           or "\u3000" <= c <= "\u303f")
        
        sample_len = len(sample_text)
        chinese_ratio = chinese_chars / max(sample_len, 1)
        
        # 中文比例超过20%认为是中文
        if chinese_ratio > 0.2:
            return True
        
        # 检查常见中文关键词
        if chinese_ratio > 0.1:
            chinese_patterns = ['的', '了', '是', '在', '我', '你', '他', '她', '它', '我们', '你们', 
                               '这个', '那个', '可以', '需要', '如果', '因为', '所以', '但是', '或者',
                               '得', '地', '着', '过', '被', '把', '让', '使', '由']
            if any(p in sample_text for p in chinese_patterns):
                return True
        
        return False

    def _translate_one(self, item):
        """单条翻译处理（内部用于并发）。"""
        text = item.get("text", "").strip()
        if not text:
            return ""
        
        # 优化：如果目标是中文且文本已经是中文，直接返回，跳过翻译
        tgt = item.get("target_lang", "zho_Hans")
        if tgt == "zho_Hans" and self._is_chinese_text(text):
            return text
        
        # 根据目标语言动态调整 prompt
        lang_map = {
            "zho_Hans": "Simplified Chinese",
            "eng_Latn": "English",
            "jpn_Jpan": "Japanese",
            "kor_Hang": "Korean"
        }
        target_lang_name = lang_map.get(tgt, "Simplified Chinese")
        prompt = f"You are a translator. Translate the following text to {target_lang_name}. Output ONLY the translation, no explanations."
        return self.chat(prompt, text)

    def translate_batch(self, texts: list, batch_size: int = 1) -> list:
        """多线程批量翻译。"""
        items = [{"text": t, "target_lang": "zho_Hans"} for t in texts]
        return self.translate_mixed_batch(items)

    def translate_mixed_batch(self, items: list, batch_size: int = 1) -> list:
        """批量翻译 - 串行批量合并(每条10个) + 并行50线程并发。"""
        if not items:
            return []
        
        results = [""] * len(items)
        BATCH = 20
        SEP = "\n||\n"
        
        need_translate = []
        for i, item in enumerate(items):
            text = (item.get("text") or "").strip()
            tgt = item.get("target_lang", "zho_Hans")
            if not text:
                continue
            if tgt == "zho_Hans" and self._is_chinese_text(text):
                results[i] = text
                continue
            need_translate.append((i, text))
        
        if not need_translate:
            return results
        
        groups = []
        for start in range(0, len(need_translate), BATCH):
            groups.append(need_translate[start:start + BATCH])
        
        def do_group(group):
            if len(group) == 1:
                idx, text = group[0]
                t = self._translate_one({"text": text, "target_lang": "zho_Hans"})
                return [(idx, t or "")]
            
            texts = [t for _, t in group]
            indices = [i for i, _ in group]
            combined = SEP.join(texts)
            
            prompt = "Translate to Chinese. Input blocks separated by '||'. Output same number of translations separated by '||'. Only translations."
            self._rate_limit()
            raw = self.chat(prompt, combined)
            
            out = []
            if raw and "||" in raw:
                parts = [p.strip() for p in raw.split("||")]
                for j, idx in enumerate(indices):
                    if j < len(parts) and parts[j]:
                        out.append((idx, parts[j]))
                    else:
                        t = self._translate_one({"text": texts[j], "target_lang": "zho_Hans"})
                        out.append((idx, t or ""))
            else:
                for j, (idx, text) in enumerate(group):
                    t = self._translate_one({"text": text, "target_lang": "zho_Hans"})
                    out.append((idx, t or ""))
            return out
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            for batch_result in executor.map(do_group, groups):
                for idx, translated in batch_result:
                    results[idx] = translated
        
        return results

    def _rate_limit(self):
        """线程安全的 RPM 限流。"""
        with self._lock:
            now = time.time()
            if now - self._window_start > 60:
                self._request_count = 0
                self._window_start = now

            self._request_count += 1
            if self._request_count >= RPM_LIMIT:
                wait = 60 - (now - self._window_start)
                if wait > 0:
                    print(f"  ⏳ 已达到 RPM 限制 ({RPM_LIMIT})，并发请求正在限速，需等待 {wait:.1f}s ...")
                    time.sleep(wait)
                self._request_count = 1
                self._window_start = time.time()
