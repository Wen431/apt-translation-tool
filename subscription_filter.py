"""
订阅邮件过滤器 — Two-Pass: 聚类统计 + AI 判定 + 规则兜底
Pass 1: 扫描全局统计 (域名+主题) 频次
Pass 1.5: AI 判定高频聚类是否为通知邮件
Pass 2: 综合过滤
"""
import csv
import sys
import re
from collections import defaultdict

# ================= 规则配置 =================

# 高频聚类阈值：(域名, 主题) 出现次数超过此值视为群发
CLUSTER_THRESHOLD = 20

# 超长发件人阈值
LONG_SENDER_THRESHOLD = 40

# 发件人地址黑名单（正则）
SENDER_PATTERNS = [
    r'(?i)^noreply@', r'(?i)^no-reply@', r'(?i)^no_reply@',
    r'(?i)^newsletter@', r'(?i)^notifications?@', r'(?i)^marketing@',
    r'(?i)^promo(tions?)?@', r'(?i)^campaign@', r'(?i)^digest@',
    r'(?i)^updates?@', r'(?i)^subscribe@', r'(?i)^mailer-daemon@',
    r'(?i)^bounce@', r'(?i)^automailer@', r'(?i)^info@',
    r'(?i)@mail\..+\.com$', r'(?i)@marketing\.',
    r'(?i)@campaign\.', r'(?i)@newsletters?\.',  r'(?i)@promo\.',
]

# Subject 特征关键词
SUBJECT_KEYWORDS = [
    'unsubscribe', 'newsletter', 'weekly digest', 'monthly digest',
    'daily digest', 'weekly update', 'monthly update',
    'promotion', 'promotional', 'special offer', 'limited time',
    'flash sale', 'exclusive offer',
    '订阅', '退订', '取消订阅', '促销', '优惠', '周报', '月刊', '简报',
]

# Content 退订标记
CONTENT_KEYWORDS = [
    'unsubscribe', 'opt-out', 'opt out', 'manage preferences',
    'email preferences', 'manage your subscription',
    'view in browser', 'view as webpage',
    'click here to unsubscribe', 'if you no longer wish to receive',
    'to stop receiving these emails',
    '点击退订', '取消订阅', '退订链接', '如不想继续收到', '管理订阅',
]

_SENDER_RE = [re.compile(p) for p in SENDER_PATTERNS]

# 解除 csv 字段大小限制
max_int = sys.maxsize
while True:
    try:
        csv.field_size_limit(max_int)
        break
    except OverflowError:
        max_int = int(max_int / 10)


def extract_domain(sender):
    """提取发件人域名。"""
    if not sender:
        return ""
    parts = sender.strip().split('@')
    return parts[1].strip() if len(parts) == 2 else ""


def pass1_scan(csv_path):
    """
    Pass 1: 扫描 CSV 建立统计画像。
    返回 (cluster_counts, long_senders_set, total_rows)
    """
    cluster_counts = defaultdict(int)  # (domain, subject) -> count
    long_senders = set()
    total_rows = 0

    with open(csv_path, 'r', encoding='utf-8-sig', errors='replace') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_rows += 1
            sender = (row.get('sender', '') or '').strip()
            subject = (row.get('subject', '') or '').strip()
            domain = extract_domain(sender)

            # 仅统计有效的域名+主题组合
            if domain and subject:
                cluster_counts[(domain, subject)] += 1

            # 仅标记包含 @ 的真实邮件地址
            if sender and '@' in sender and len(sender) >= LONG_SENDER_THRESHOLD:
                long_senders.add(sender)

            if total_rows % 100000 == 0:
                print(f"  扫描中... {total_rows} 行", end='\r')

    print(f"  扫描完成: {total_rows} 行")
    return cluster_counts, long_senders, total_rows


def pass1_5_ai_judge(cluster_counts, translator):
    """
    Pass 1.5: 将高频聚类交由 AI 判定是否为通知/订阅邮件。
    返回需要过滤的 (domain, subject) 集合。
    """
    # 筛出高频聚类
    high_freq = [(k, v) for k, v in cluster_counts.items() if v > CLUSTER_THRESHOLD]
    high_freq.sort(key=lambda x: x[1], reverse=True)

    if not high_freq:
        print("  没有发现高频聚类组。")
        return set()

    print(f"  发现 {len(high_freq)} 个高频聚类组，正在 AI 判定...")

    # 构建批量判定 prompt
    # 每批最多 30 个
    filter_set = set()
    batch_size = 30

    for i in range(0, len(high_freq), batch_size):
        batch = high_freq[i:i + batch_size]
        lines = []
        for idx, ((domain, subject), count) in enumerate(batch):
            lines.append(f"{idx + 1}. [{count}次] {domain} | {subject[:80]}")

        system_prompt = (
            "你是邮件分类专家。用户会给你一批邮件模式（域名+主题+出现次数），"
            "请判断每条是否为系统通知、自动提醒、营销推广、订阅邮件、定期报告等机器自动发送的邮件。"
            "对每一条回答 YES（是机器/通知邮件）或 NO（是正常人工邮件）。"
            "仅输出编号和判定结果，格式如 '1. YES'，每行一个。"
        )

        try:
            if hasattr(translator, 'chat'):
                result = translator.chat(system_prompt, "\n".join(lines))
            else:
                # NLLB 等没有 chat，使用兜底
                result = ""
            # 解析 AI 回答
            for line in result.strip().split('\n'):
                line = line.strip()
                if not line:
                    continue
                # 尝试解析 "1. YES" 格式
                parts = line.split('.')
                if len(parts) >= 2:
                    try:
                        num = int(parts[0].strip()) - 1
                        answer = '.'.join(parts[1:]).strip().upper()
                        if 'YES' in answer and 0 <= num < len(batch):
                            (domain, subject), count = batch[num]
                            filter_set.add((domain, subject))
                    except (ValueError, IndexError):
                        continue
        except Exception as e:
            print(f"  ⚠️ AI 判定失败: {e}，将使用阈值兜底")
            # 兜底：高频全部标记
            for (domain, subject), count in batch:
                if count > CLUSTER_THRESHOLD * 5:  # 非常高频的直接过滤
                    filter_set.add((domain, subject))

    print(f"  AI 判定完成: {len(filter_set)}/{len(high_freq)} 个聚类组将被过滤")
    return filter_set


def check_rules(sender, subject, content):
    """检查规则（发件人黑名单 + Subject关键词 + Content关键词）。"""
    sender = (sender or "").strip()
    subject_lower = (subject or "").lower()
    content_lower = (content or "").lower()

    for pat in _SENDER_RE:
        if pat.search(sender):
            return f"规则:sender:{pat.pattern}"

    for kw in SUBJECT_KEYWORDS:
        if kw in subject_lower:
            return f"规则:subject:{kw}"

    for kw in CONTENT_KEYWORDS:
        if kw in content_lower:
            return f"规则:content:{kw}"

    return ""
