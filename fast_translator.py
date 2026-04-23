#!/usr/bin/env python3
import re
import json
import os
from typing import List, Dict, Optional

class FastTranslator:
    LOCAL_DICT = {}
    
    def __init__(self):
        self._load_dict()
    
    def _load_dict(self):
        dict_path = os.path.join(os.path.dirname(__file__), "translation_dict.json")
        if os.path.exists(dict_path):
            with open(dict_path, "r", encoding="utf-8") as f:
                self.LOCAL_DICT = json.load(f)
        
        self.LOCAL_DICT.update({
            "the": "这", "be": "是", "to": "到", "of": "的", "and": "和", "a": "一个",
            "in": "在", "that": "那个", "have": "有", "it": "它", "for": "为了",
            "not": "不", "on": "在", "with": "和", "he": "他", "as": "作为", "you": "你",
            "do": "做", "at": "在", "this": "这个", "but": "但是", "his": "他的", "by": "通过",
            "from": "从", "they": "他们", "we": "我们", "say": "说", "her": "她的", "she": "她",
            "or": "或", "an": "一个", "will": "将", "my": "我的", "one": "一个", "all": "所有",
            "would": "会", "there": "那里", "their": "他们的", "what": "什么", "so": "所以",
            "up": "向上", "out": "出", "if": "如果", "about": "关于", "who": "谁", "get": "得到",
            "which": "哪个", "go": "去", "me": "我", "when": "当", "make": "制造", "can": "能",
            "like": "喜欢", "time": "时间", "no": "不", "just": "只是", "him": "他", "know": "知道",
            "take": "拿", "people": "人们", "into": "进入", "year": "年", "your": "你的", "good": "好",
            "some": "一些", "could": "能够", "them": "他们", "see": "看", "other": "其他", "than": "比",
            "then": "然后", "now": "现在", "look": "看", "only": "只有", "come": "来", "its": "它的",
            "over": "超过", "think": "想", "also": "也", "back": "返回", "after": "之后", "use": "使用",
            "two": "两个", "how": "如何", "our": "我们的", "work": "工作", "first": "第一", "well": "好",
            "way": "方式", "even": "甚至", "new": "新", "want": "想要", "because": "因为", "any": "任何",
            "is": "是", "was": "是", "are": "是", "were": "是", "been": "是", "has": "有", "had": "有",
            "did": "做", "does": "做", "shall": "将", "should": "应该", "may": "可能", "might": "可能",
            "must": "必须", "need": "需要",
            "email": "邮件", "subject": "主题", "content": "内容", "message": "消息",
            "send": "发送", "receive": "接收", "reply": "回复", "forward": "转发",
            "meeting": "会议", "project": "项目", "update": "更新", "report": "报告",
            "schedule": "日程", "task": "任务", "issue": "问题", "request": "请求",
            "review": "审核", "approve": "批准", "cancel": "取消", "confirm": "确认",
            "please": "请", "thank": "感谢", "thanks": "谢谢", "sorry": "抱歉",
            "hello": "你好", "hi": "你好", "dear": "尊敬的", "regards": "问候",
            "sincerely": "真诚地", "best": "最好的", "welcome": "欢迎",
            "help": "帮助", "support": "支持", "service": "服务", "system": "系统",
            "data": "数据", "file": "文件", "document": "文档", "attachment": "附件",
            "link": "链接", "page": "页面", "site": "网站", "server": "服务器",
            "network": "网络", "security": "安全", "password": "密码", "account": "账户",
            "user": "用户", "admin": "管理员", "manager": "经理", "member": "成员",
            "team": "团队", "group": "组", "company": "公司", "department": "部门",
            "office": "办公室", "location": "位置", "address": "地址", "phone": "电话",
            "number": "数字", "name": "姓名", "title": "标题", "description": "描述",
            "type": "类型", "status": "状态", "version": "版本", "date": "日期",
            "start": "开始", "end": "结束", "begin": "开始", "finish": "完成",
            "create": "创建", "delete": "删除", "update": "更新", "save": "保存",
            "open": "打开", "close": "关闭", "run": "运行", "stop": "停止",
            "test": "测试", "build": "构建", "deploy": "部署", "release": "发布",
            "error": "错误", "warning": "警告", "success": "成功", "fail": "失败",
            "true": "真", "false": "假", "null": "空", "empty": "空",
            "yes": "是", "no": "不", "ok": "好的", "done": "完成",
            "monday": "星期一", "tuesday": "星期二", "wednesday": "星期三",
            "thursday": "星期四", "friday": "星期五", "saturday": "星期六", "sunday": "星期日",
            "january": "一月", "february": "二月", "march": "三月", "april": "四月",
            "may": "五月", "june": "六月", "july": "七月", "august": "八月",
            "september": "九月", "october": "十月", "november": "十一月", "december": "十二月",
            "today": "今天", "tomorrow": "明天", "yesterday": "昨天",
            "morning": "早上", "afternoon": "下午", "evening": "晚上", "night": "夜晚",
            "china": "中国", "chinese": "中文", "english": "英语", "language": "语言",
            "translate": "翻译", "original": "原文", "result": "结果",
        })
    
    def _is_chinese(self, text):
        if not text:
            return False
        sample = text[:200]
        count = sum(1 for c in sample if '\u4e00' <= c <= '\u9fff' or '\u3400' <= c <= '\u4dbf')
        return count / max(len(sample), 1) > 0.15
    
    def _translate_text(self, text):
        if not text or not text.strip():
            return ""
        
        text = text.strip()
        
        if self._is_chinese(text):
            return text
        
        words = re.findall(r"[a-zA-Z]+(?:'[a-zA-Z]+)?|[^\sa-zA-Z]+", text)
        
        translated = []
        for word in words:
            lower = word.lower()
            if lower in self.LOCAL_DICT:
                translated.append(self.LOCAL_DICT[lower])
            elif word[0].isupper() and lower in self.LOCAL_DICT:
                zh = self.LOCAL_DICT[lower]
                translated.append(zh)
            else:
                translated.append(word)
        
        result = "".join(translated)
        
        if not result or not any('\u4e00' <= c <= '\u9fff' for c in result):
            from azure_translator import AzureTranslator
            if not hasattr(self, '_azure'):
                self._azure = AzureTranslator()
            return self._azure._translate_one({"text": text, "target_lang": "zho_Hans"}) or text
        
        return result
    
    def translate_single(self, text):
        return self._translate_text(text)
    
    def translate_batch(self, texts):
        return [self._translate_text(t) for t in texts]
    
    def translate_mixed_batch(self, items):
        results = []
        for item in items:
            text = (item.get("text") or "").strip()
            results.append(self._translate_text(text))
        return results
    
    def check_health(self):
        return True


if __name__ == "__main__":
    import time
    
    t = FastTranslator()
    
    tests = [
        "Hello World",
        "Email subject about project update meeting",
        "Please review the attached document",
        "This is test content for email number 5",
        "The quick brown fox jumps over the lazy dog",
        "这是一封中文邮件",
        "Meeting schedule for next week",
        "Security update required for your account",
    ]
    
    for text in tests:
        print(f"  {text}")
        print(f"  -> {t.translate_single(text)}")
        print()
    
    bench = tests * 200
    t0 = time.time()
    results = t.translate_batch(bench)
    t1 = time.time()
    speed = len(bench) / (t1 - t0)
    print(f"Batch {len(bench)} items in {t1-t0:.3f}s = {speed:.0f} items/s")
    print(f"Rows/s (2 cols): {speed/2:.0f}")
