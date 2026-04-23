# NLLB 翻译工具集 - 使用说明

## 工具总览

本项目包含以下翻译相关的模块和脚本：

| 文件 | 用途 |
|------|------|
| `nllb_translator.py` | 底层 API 客户端，封装了 NLLB Docker 翻译接口 |
| `translate_csv.py` | **纯翻译工具**：翻译 CSV 中的 subject + content，保留原始结构 |
| `csv_pipeline.py` | **完整管线**：字段提取 → 正文裁剪 → 订阅过滤 → 翻译 |

### 功能对比

| 功能 | `csv_pipeline.py` | `translate_csv.py` |
|------|:--:|:--:|
| 字段选择（只保留指定列） | ✅ | ❌ 保留全部列 |
| content 正文裁剪（如 325 字） | ✅ | ❌ 原文完整保留 |
| 订阅/垃圾邮件过滤 | ✅ | ❌ |
| 翻译 subject + content | ✅ | ✅ |
| 超大文件流式处理 (20GB+) | 部分 | ✅ |
| 断点续翻 (Ctrl+C) | ✅ | ✅ |
| 自动语言检测 | ❌ | ✅ |
| 进度条 + 剩余时间估算 | 基础 | ✅ |

---

## 1. 环境要求

- Python 3.8+
- `requests` 库（`pip install requests`）
- NLLB Docker 翻译服务已启动（默认地址 `http://192.168.212.134:8001`）

---

## 2. translate_csv.py（纯翻译）

### 基本用法

```bash
# 翻译指定文件
python3 translate_csv.py 谨0311-20260311_113108.csv

# 翻译当前目录所有 csv（自动排除已翻译的）
python3 translate_csv.py

# 调大批次加速
python3 translate_csv.py 某文件.csv --batch 16

# 指定其他 API 地址
python3 translate_csv.py 某文件.csv --api http://127.0.0.1:8001
```

### 行为说明

- **翻译字段**：`subject` 和 `content`
- **翻译结果**：追加在原字段后，用 `----<翻译>---` 分隔
- **输出文件**：自动重命名为 `{日期范围}_翻译_{原文件名}.csv`，保存在当前目录
- **超大文件**：逐行流式处理，内存占用极低，20GB+ 无压力
- **断点续翻**：随时 `Ctrl+C` 中断，再次运行自动从上次位置继续
- **语言检测**：根据 CSV 的 `langid` 字段自动选择翻译方向（中→英 或 英→中）
- **content 截断**：超长正文截断为 800 字后发送给翻译 API，节约 GPU 资源（原文完整保留）

### 运行效果

```text
╔══════════════════════════════════════════════╗
║   🌐 NLLB CSV 翻译工具                       ║
║   翻译 subject + content → 追加翻译           ║
║   支持超大文件 (20GB+) & 断点续翻 (Ctrl+C)    ║
╚══════════════════════════════════════════════╝

  📄 文件: 谨0311-20260311_113108.csv
  📦 大小: 7.8 MB
  翻译中 |██░░░░░░░░░░░░░░░░░░░░░░░░░░░░| 150行 (5.6%) 3.1行/s 剩余≈13分19秒
```

---

## 3. csv_pipeline.py（完整管线）

交互式 CLI 向导，包含字段提取、正文裁剪、订阅过滤、翻译四大步骤。

```bash
python3 csv_pipeline.py

# 非交互模式（使用默认配置）
python3 csv_pipeline.py --no-interactive
```

---

## 4. nllb_translator.py（底层 API 客户端）

在 Python 代码中直接调用翻译能力：

```python
from nllb_translator import NLLBTranslator

translator = NLLBTranslator()  # 默认 http://192.168.212.134:8001

# 检查接口可用性
translator.check_health()  # → True / False

# 单条翻译（英→中）
translator.translate("Hello, world!")  # → "你好,世界!"

# 同语种批量翻译
translator.translate_batch(["Hello", "Good morning"])

# 混合语种批量翻译
translator.translate_mixed_batch([
    {"text": "你好", "source_lang": "zho_Hans", "target_lang": "eng_Latn"},
    {"text": "Hello", "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
])
```

### 自定义配置

```python
translator = NLLBTranslator(
    api_url="http://127.0.0.1:8001",  # API 地址
    src_lang="jpn_Jpan",              # 默认源语言
    tgt_lang="zho_Hans"               # 默认目标语言
)
```

### 常用语言代码

| 语言 | 代码 |
|------|------|
| 中文（简体） | `zho_Hans` |
| 中文（繁体） | `zho_Hant` |
| 英文 | `eng_Latn` |
| 日文 | `jpn_Jpan` |
| 韩文 | `kor_Hang` |
| 俄文 | `rus_Cyrl` |
| 西班牙文 | `spa_Latn` |
