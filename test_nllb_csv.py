#!/usr/bin/env python3
"""
NLLB Docker 翻译器 - CSV 实战测试脚本
从指定 CSV 中读取邮件主题，调用 NLLB API 进行翻译，并展示进度条。
"""
import csv
import sys
import os
import time

# 解除 csv 字段大小限制
_max = sys.maxsize
while True:
    try:
        csv.field_size_limit(_max)
        break
    except OverflowError:
        _max = int(_max / 10)

from nllb_translator import NLLBTranslator

# ============ 配置 ============
CSV_FILE = "谨0311-20260311_113108.csv"
SAMPLE_COUNT = 20            # 测试翻译多少条
BATCH_SIZE = 8               # 每批发送几条
# ===============================

BAR_WIDTH = 30  # 进度条宽度

def progress_bar(current, total, prefix="", suffix="", width=BAR_WIDTH):
    """打印一个漂亮的进度条。"""
    pct = current / total if total else 0
    filled = int(width * pct)
    bar = "█" * filled + "░" * (width - filled)
    sys.stdout.write(f"\r  {prefix} |{bar}| {current}/{total} ({pct*100:.0f}%) {suffix}")
    sys.stdout.flush()


def collect_samples(csv_path, count):
    """从 CSV 中收集中英文主题样本。"""
    en_samples = []
    zh_samples = []
    
    with open(csv_path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            subject = (row.get("subject", "") or "").strip()
            langid = (row.get("langid", "") or "").strip()
            if not subject or len(subject) < 5:
                continue
            if langid == "en" and len(en_samples) < count:
                en_samples.append(subject)
            elif langid == "zh" and len(zh_samples) < count:
                zh_samples.append(subject)
            if len(en_samples) >= count and len(zh_samples) >= count:
                break
    return en_samples, zh_samples


def main():
    print()
    print("╔═══════════════════════════════════════════════════╗")
    print("║   🌐 NLLB Docker 翻译器 - CSV 实战测试            ║")
    print("╚═══════════════════════════════════════════════════╝")
    print()

    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CSV_FILE)
    if not os.path.exists(csv_path):
        print(f"  ❌ 找不到 CSV 文件: {csv_path}")
        sys.exit(1)

    # ── Step 1: 初始化翻译器 ──
    print("━━━ Step 1/4: 初始化翻译器 ━━━")
    translator = NLLBTranslator()
    
    print("  检查 API 连通性...", end="")
    if translator.check_health():
        print(" ✅ 连接成功!")
    else:
        print(" ❌ 无法连接! 请确认 NLLB Docker 服务已启动。")
        sys.exit(1)
    print()

    # ── Step 2: 从 CSV 提取样本 ──
    print("━━━ Step 2/4: 从 CSV 提取样本 ━━━")
    print(f"  源文件: {CSV_FILE}")
    print(f"  目标数量: 英文 {SAMPLE_COUNT} 条 + 中文 {SAMPLE_COUNT} 条")

    en_samples, zh_samples = collect_samples(csv_path, SAMPLE_COUNT)
    # 去重
    en_samples = list(dict.fromkeys(en_samples))
    zh_samples = list(dict.fromkeys(zh_samples))

    print(f"  实际提取: 英文 {len(en_samples)} 条 (去重), 中文 {len(zh_samples)} 条 (去重)")
    print()

    # ── Step 3: 英文 → 中文 批量翻译 ──
    print("━━━ Step 3/4: 英文 → 中文 批量翻译 ━━━")
    if not en_samples:
        print("  ⚠️  没有找到英文样本，跳过。")
    else:
        en_results = []
        total = len(en_samples)
        start = time.time()

        for i in range(0, total, BATCH_SIZE):
            batch = en_samples[i:i + BATCH_SIZE]
            translated = translator.translate_batch(batch)
            en_results.extend(translated)
            progress_bar(min(i + BATCH_SIZE, total), total,
                         prefix="翻译中",
                         suffix=f"{time.time()-start:.1f}s")
        print()  # 换行

        elapsed = time.time() - start
        print(f"\n  ✅ 完成! {total} 条, 耗时 {elapsed:.1f}s, 速度 {total/elapsed:.1f} 条/s\n")

        print("  ┌─────────────────────────────────────────────────────────────┐")
        for idx, (orig, trans) in enumerate(zip(en_samples, en_results)):
            print(f"  │ {idx+1:>2}. 原文: {orig[:50]}{'...' if len(orig)>50 else ''}")
            print(f"  │     译文: {trans[:50]}{'...' if len(trans)>50 else ''}")
            if idx < len(en_samples) - 1:
                print(f"  │{'─'*60}")
        print("  └─────────────────────────────────────────────────────────────┘")
    print()

    # ── Step 4: 中文 → 英文 批量翻译 ──
    print("━━━ Step 4/4: 中文 → 英文 批量翻译 ━━━")
    if not zh_samples:
        print("  ⚠️  没有找到中文样本，跳过。")
    else:
        # 切换语言方向
        translator_zh2en = NLLBTranslator(src_lang="zho_Hans", tgt_lang="eng_Latn")
        zh_results = []
        total = len(zh_samples)
        start = time.time()

        for i in range(0, total, BATCH_SIZE):
            batch = zh_samples[i:i + BATCH_SIZE]
            translated = translator_zh2en.translate_batch(batch)
            zh_results.extend(translated)
            progress_bar(min(i + BATCH_SIZE, total), total,
                         prefix="翻译中",
                         suffix=f"{time.time()-start:.1f}s")
        print()  # 换行

        elapsed = time.time() - start
        print(f"\n  ✅ 完成! {total} 条, 耗时 {elapsed:.1f}s, 速度 {total/elapsed:.1f} 条/s\n")

        print("  ┌─────────────────────────────────────────────────────────────┐")
        for idx, (orig, trans) in enumerate(zip(zh_samples, zh_results)):
            print(f"  │ {idx+1:>2}. 原文: {orig[:50]}{'...' if len(orig)>50 else ''}")
            print(f"  │     译文: {trans[:50]}{'...' if len(trans)>50 else ''}")
            if idx < len(zh_samples) - 1:
                print(f"  │{'─'*60}")
        print("  └─────────────────────────────────────────────────────────────┘")
    print()

    # ── 总结 ──
    total_translated = len(en_samples) + len(zh_samples)
    print("╔═══════════════════════════════════════════════════╗")
    print(f"║   🎉 测试完成! 共翻译 {total_translated} 条邮件主题             ║")
    print(f"║   📡 API 地址: {translator.api_url:<35}║")
    print("╚═══════════════════════════════════════════════════╝")
    print()


if __name__ == "__main__":
    main()
