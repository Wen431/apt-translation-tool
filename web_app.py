#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import sys
import webbrowser
import urllib.parse
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from io import BytesIO

import pandas as pd


def read_csv_safe(path, **kwargs):
    for enc in ["utf-8", "utf-8-sig", "gbk", "gb2312", "latin1"]:
        try:
            return pd.read_csv(path, encoding=enc, **kwargs)
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"无法识别文件编码: {path}")


CSV_DIR = Path.cwd()
csv_files = sorted([f for f in CSV_DIR.glob("*.csv") if f.is_file()])

if not csv_files:
    print("❌ 当前目录没有CSV文件")
    sys.exit(1)

print(f"📄 发现 {len(csv_files)} 个CSV文件:")
for f in csv_files:
    print(f"   - {f.name}")


class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def _json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _html(self, html):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self._html(PAGE_HTML)
        elif path == "/api/files":
            self._handle_files()
        elif path.startswith("/api/scan/"):
            self._handle_scan(path)
        elif path.startswith("/api/preview/"):
            self._handle_preview(parsed)
        elif path.startswith("/api/full/"):
            self._handle_full(parsed)
        else:
            self.send_error(404)

    def _resolve_file(self, path_prefix):
        filename = urllib.parse.unquote(path[len(path_prefix):])
        filepath = CSV_DIR / filename
        if not filepath.exists() or not filepath.is_file():
            return None, None
        return filename, filepath

    def _handle_files(self):
        files = []
        for f in csv_files:
            files.append({
                "name": f.name,
                "size": f.stat().st_size,
                "size_text": self._fmt_size(f.stat().st_size)
            })
        self._json({"files": files})

    def _handle_scan(self, path):
        filename, filepath = self._resolve_file("/api/scan/")
        if not filepath:
            self._json({"error": "文件不存在"}, 404)
            return
        try:
            df = read_csv_safe(filepath, nrows=5)
            total_rows = sum(1 for _ in open(filepath, "r", encoding="utf-8", errors="ignore")) - 1
            fields = []
            for col in df.columns:
                fields.append({
                    "name": col,
                    "dtype": str(df[col].dtype),
                    "sample": str(df[col].iloc[0])[:100] if len(df) > 0 else ""
                })
            self._json({
                "success": True,
                "fields": fields,
                "total_rows": total_rows,
                "total_cols": len(fields),
                "filename": filename
            })
        except Exception as e:
            self._json({"error": str(e)}, 500)

    def _handle_preview(self, parsed):
        filename, filepath = self._resolve_file("/api/preview/")
        if not filepath:
            self._json({"error": "文件不存在"}, 404)
            return
        params = urllib.parse.parse_qs(parsed.query)
        cols_param = params.get("cols", [None])[0]
        rows = int(params.get("rows", [20])[0])
        try:
            usecols = json.loads(cols_param) if cols_param else None
            df = read_csv_safe(filepath, usecols=usecols, nrows=rows)
            self._json({
                "success": True,
                "columns": df.columns.tolist(),
                "rows": df.values.tolist(),
                "row_count": len(df)
            })
        except Exception as e:
            self._json({"error": str(e)}, 500)

    def _handle_full(self, parsed):
        filename, filepath = self._resolve_file("/api/full/")
        if not filepath:
            self._json({"error": "文件不存在"}, 404)
            return
        params = urllib.parse.parse_qs(parsed.query)
        cols_param = params.get("cols", [None])[0]
        try:
            usecols = json.loads(cols_param) if cols_param else None
            df = read_csv_safe(filepath, usecols=usecols)
            self._json({
                "success": True,
                "columns": df.columns.tolist(),
                "rows": df.values.tolist(),
                "row_count": len(df)
            })
        except Exception as e:
            self._json({"error": str(e)}, 500)

    @staticmethod
    def _fmt_size(n):
        for u in ["B", "KB", "MB", "GB"]:
            if n < 1024:
                return f"{n:.1f} {u}"
            n /= 1024
        return f"{n:.1f} TB"


PAGE_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CSV 数据分析助手</title>
<style>
:root {
    --bg: #0a0c10;
    --surface: #12151e;
    --card: #181c28;
    --card-hover: #1e2333;
    --border: #262d42;
    --border-light: #323b55;
    --text: #e8ecf4;
    --text2: #8892aa;
    --text3: #5a6380;
    --blue: #5b8def;
    --blue-bg: rgba(91,141,239,.12);
    --blue-glow: rgba(91,141,239,.25);
    --green: #3dd68c;
    --green-bg: rgba(61,214,140,.1);
    --orange: #f0a050;
    --orange-bg: rgba(240,160,80,.1);
    --red: #ef5f5f;
    --red-bg: rgba(239,95,95,.1);
    --purple: #a78bfa;
    --purple-bg: rgba(167,139,250,.1);
    --cyan: #22d3ee;
    --cyan-bg: rgba(34,211,238,.1);
    --radius: 14px;
    --radius-sm: 8px;
    --shadow: 0 4px 24px rgba(0,0,0,.3);
    --transition: .25s cubic-bezier(.4,0,.2,1);
}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;overflow-x:hidden}

.topbar{background:var(--surface);border-bottom:1px solid var(--border);padding:0 32px;height:56px;display:flex;align-items:center;position:sticky;top:0;z-index:100;backdrop-filter:blur(12px)}
.topbar-brand{display:flex;align-items:center;gap:10px;font-size:17px;font-weight:700;letter-spacing:-.3px}
.topbar-brand .icon{width:32px;height:32px;background:linear-gradient(135deg,var(--blue),var(--purple));border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:16px}
.topbar-right{margin-left:auto;display:flex;align-items:center;gap:16px}
.topbar-file{background:var(--card);border:1px solid var(--border);color:var(--text);padding:7px 14px;border-radius:var(--radius-sm);font-size:13px;cursor:pointer;min-width:240px;transition:border var(--transition)}
.topbar-file:focus{outline:none;border-color:var(--blue)}
.topbar-file option{background:var(--card);color:var(--text)}
.topbar-hint{font-size:12px;color:var(--text3)}

.app{max-width:1200px;margin:0 auto;padding:32px 32px 80px}

.welcome{animation:fadeUp .5s ease}
@keyframes fadeUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}

.hero{text-align:center;padding:48px 0 40px}
.hero-icon{width:80px;height:80px;background:linear-gradient(135deg,var(--blue),var(--purple));border-radius:24px;display:inline-flex;align-items:center;justify-content:center;font-size:36px;margin-bottom:20px;box-shadow:0 8px 32px rgba(91,141,239,.25)}
.hero h1{font-size:32px;font-weight:800;letter-spacing:-.5px;margin-bottom:8px}
.hero h1 span{background:linear-gradient(135deg,var(--blue),var(--purple));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{color:var(--text2);font-size:16px;max-width:520px;margin:0 auto;line-height:1.7}

.features{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:40px}
.feat{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:20px;text-align:center;transition:all var(--transition);cursor:default}
.feat:hover{border-color:var(--blue);transform:translateY(-3px);box-shadow:0 8px 24px rgba(0,0,0,.3)}
.feat-icon{width:44px;height:44px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;font-size:20px;margin-bottom:12px}
.feat-icon.blue{background:var(--blue-bg)}
.feat-icon.green{background:var(--green-bg)}
.feat-icon.orange{background:var(--orange-bg)}
.feat-icon.purple{background:var(--purple-bg)}
.feat h3{font-size:14px;font-weight:700;margin-bottom:4px}
.feat p{font-size:12px;color:var(--text2);line-height:1.5}

.start-area{text-align:center;padding:24px 0}
.start-area .cta-btn{display:inline-flex;align-items:center;gap:10px;background:linear-gradient(135deg,var(--blue),#7c6bff);color:#fff;border:none;padding:16px 40px;border-radius:50px;font-size:16px;font-weight:700;cursor:pointer;transition:all var(--transition);box-shadow:0 4px 20px rgba(91,141,239,.35)}
.start-area .cta-btn:hover{transform:translateY(-2px);box-shadow:0 8px 32px rgba(91,141,239,.45)}
.start-area .cta-btn:disabled{opacity:.5;cursor:not-allowed;transform:none;box-shadow:none}

.workflow{display:none}
.workflow.active{display:block;animation:fadeUp .4s ease}

.progress-bar{display:flex;align-items:center;gap:0;margin-bottom:36px;padding:0 8px}
.prog-step{display:flex;align-items:center;gap:0;flex:1}
.prog-node{width:40px;height:40px;border-radius:50%;background:var(--card);border:2px solid var(--border);display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:var(--text3);flex-shrink:0;transition:all var(--transition);position:relative;z-index:2}
.prog-node.active{background:var(--blue);border-color:var(--blue);color:#fff;box-shadow:0 0 20px var(--blue-glow)}
.prog-node.done{background:var(--green);border-color:var(--green);color:#fff}
.prog-node.done::after{content:'✓';font-size:15px}
.prog-node.done span{display:none}
.prog-line{flex:1;height:3px;background:var(--border);margin:0 4px;transition:background var(--transition)}
.prog-line.done{background:var(--green)}
.prog-labels{display:flex;justify-content:space-between;margin-top:8px;padding:0 4px}
.prog-label{font-size:12px;color:var(--text3);text-align:center;width:80px;transition:color var(--transition)}
.prog-label.active{color:var(--text);font-weight:600}

.step-panel{display:none;animation:fadeUp .35s ease}
.step-panel.visible{display:block}

.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:28px;margin-bottom:20px;transition:border var(--transition)}
.card:hover{border-color:var(--border-light)}
.card-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:20px}
.card-title{font-size:18px;font-weight:700;display:flex;align-items:center;gap:10px}
.card-title .icon{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:18px}
.card-desc{color:var(--text2);font-size:14px;line-height:1.7;margin-bottom:20px;padding:12px 16px;background:var(--surface);border-radius:var(--radius-sm);border-left:3px solid var(--blue)}

.btn{display:inline-flex;align-items:center;gap:8px;padding:10px 24px;border-radius:var(--radius-sm);border:none;cursor:pointer;font-size:14px;font-weight:600;transition:all var(--transition);font-family:inherit}
.btn-primary{background:var(--blue);color:#fff}
.btn-primary:hover{background:#4a7de0;transform:translateY(-1px);box-shadow:0 4px 16px rgba(91,141,239,.3)}
.btn-ghost{background:transparent;color:var(--text2);border:1px solid var(--border)}
.btn-ghost:hover{border-color:var(--blue);color:var(--text)}
.btn-success{background:var(--green);color:#0a0c10;font-weight:700}
.btn-success:hover{filter:brightness(1.1);transform:translateY(-1px)}
.btn-danger{background:var(--red-bg);color:var(--red)}
.btn:disabled{opacity:.4;cursor:not-allowed;transform:none!important;box-shadow:none!important}
.btn-lg{padding:14px 32px;font-size:15px;border-radius:12px}

.nav-row{display:flex;align-items:center;justify-content:space-between;margin-top:28px;padding-top:20px;border-top:1px solid var(--border)}

.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:24px}
.stat{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:16px;text-align:center}
.stat-val{font-size:26px;font-weight:800;background:linear-gradient(135deg,var(--blue),var(--cyan));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.stat-label{font-size:12px;color:var(--text3);margin-top:4px}

.type-tabs{display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap}
.type-tab{padding:6px 16px;border-radius:20px;font-size:13px;cursor:pointer;transition:all var(--transition);border:1px solid var(--border);background:transparent;color:var(--text2);font-family:inherit}
.type-tab:hover{border-color:var(--blue)}
.type-tab.active{background:var(--blue);border-color:var(--blue);color:#fff}
.type-tab .count{font-weight:700;margin-left:4px}

.field-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin-top:16px}
.field-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:12px 14px;cursor:pointer;transition:all var(--transition);display:flex;align-items:flex-start;gap:10px;user-select:none}
.field-card:hover{border-color:var(--blue);background:var(--card-hover)}
.field-card.selected{border-color:var(--blue);background:var(--blue-bg)}
.field-check{width:18px;height:18px;border:2px solid var(--border-light);border-radius:5px;flex-shrink:0;margin-top:1px;display:flex;align-items:center;justify-content:center;transition:all var(--transition);font-size:10px}
.field-card.selected .field-check{background:var(--blue);border-color:var(--blue);color:#fff}
.field-name{font-weight:600;font-size:13px;word-break:break-all;line-height:1.4}
.field-meta{font-size:11px;color:var(--text3);margin-top:3px;display:flex;gap:8px;align-items:center}
.field-dtype{padding:1px 6px;border-radius:4px;font-size:10px;font-weight:600}
.dtype-num{background:var(--cyan-bg);color:var(--cyan)}
.dtype-text{background:var(--purple-bg);color:var(--purple)}
.dtype-bool{background:var(--orange-bg);color:var(--orange)}
.dtype-other{background:var(--blue-bg);color:var(--blue)}

.toolbar{display:flex;align-items:center;gap:10px;margin-bottom:16px;flex-wrap:wrap}
.search-box{background:var(--surface);border:1px solid var(--border);color:var(--text);padding:8px 14px 8px 36px;border-radius:var(--radius-sm);font-size:13px;width:260px;transition:border var(--transition);font-family:inherit;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='%235a6380' viewBox='0 0 16 16'%3E%3Cpath d='M11.742 10.344a6.5 6.5 0 10-1.397 1.398h-.001l3.85 3.85a1 1 0 001.415-1.414l-3.85-3.85zm-5.242.156a5 5 0 110-10 5 5 0 010 10z'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:12px center}
.search-box:focus{outline:none;border-color:var(--blue)}
.search-box::placeholder{color:var(--text3)}
.badge{background:var(--surface);border:1px solid var(--border);padding:4px 14px;border-radius:20px;font-size:12px;color:var(--text2)}
.badge strong{color:var(--text)}

.table-wrap{overflow:auto;border:1px solid var(--border);border-radius:var(--radius);max-height:520px}
.table-wrap table{width:100%;border-collapse:collapse;font-size:13px}
.table-wrap th{background:var(--surface);color:var(--text);padding:10px 16px;text-align:left;position:sticky;top:0;font-weight:600;white-space:nowrap;z-index:2;border-bottom:1px solid var(--border)}
.table-wrap td{padding:8px 16px;border-top:1px solid var(--border);white-space:nowrap;max-width:300px;overflow:hidden;text-overflow:ellipsis}
.table-wrap tr:hover td{background:rgba(91,141,239,.04)}

.pagination{display:flex;align-items:center;justify-content:center;gap:12px;margin-top:20px}
.page-info{font-size:13px;color:var(--text2)}

.export-bar{display:flex;gap:10px;margin-top:20px}

.loading{text-align:center;padding:48px 20px;color:var(--text2)}
.spinner{display:inline-block;width:36px;height:36px;border:3px solid var(--border);border-top-color:var(--blue);border-radius:50%;animation:spin .7s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}

.toast{position:fixed;top:72px;right:24px;background:var(--card);border:1px solid var(--green);color:var(--green);padding:14px 22px;border-radius:var(--radius-sm);font-size:14px;font-weight:600;z-index:999;opacity:0;transform:translateX(40px);transition:all .3s;pointer-events:none;box-shadow:var(--shadow)}
.toast.show{opacity:1;transform:translateX(0)}
.toast.error{border-color:var(--red);color:var(--red)}

.tip-box{display:flex;gap:12px;padding:14px 18px;background:var(--blue-bg);border:1px solid rgba(91,141,239,.2);border-radius:var(--radius-sm);margin-bottom:20px;font-size:13px;color:var(--text2);line-height:1.6;align-items:flex-start}
.tip-box .tip-icon{font-size:18px;flex-shrink:0;margin-top:1px}

.input-row{display:flex;align-items:center;gap:12px;margin-bottom:16px}
.input-row label{font-size:13px;color:var(--text2);white-space:nowrap}
.input-sm{background:var(--surface);border:1px solid var(--border);color:var(--text);padding:7px 12px;border-radius:var(--radius-sm);font-size:13px;width:80px;text-align:center;font-family:inherit}
.input-sm:focus{outline:none;border-color:var(--blue)}
</style>
</head>
<body>

<div class="topbar">
    <div class="topbar-brand">
        <div class="icon">📊</div>
        CSV 数据分析助手
    </div>
    <div class="topbar-right">
        <select class="topbar-file" id="fileSelect"><option value="">请选择CSV文件...</option></select>
        <span class="topbar-hint" id="fileHint"></span>
    </div>
</div>

<div class="app">
    <div class="welcome" id="welcomeView">
        <div class="hero">
            <div class="hero-icon">📊</div>
            <h1><span>CSV 数据分析助手</span></h1>
            <p>快速扫描、选择字段、预览和导出CSV数据。<br>只需四步，轻松掌握你的数据全貌。</p>
        </div>

        <div class="features">
            <div class="feat">
                <div class="feat-icon blue">🔍</div>
                <h3>扫描字段</h3>
                <p>一键扫描CSV文件的所有字段，查看数据类型和示例值</p>
            </div>
            <div class="feat">
                <div class="feat-icon green">✅</div>
                <h3>选择字段</h3>
                <p>按需选择关注的字段，支持搜索、按类型筛选</p>
            </div>
            <div class="feat">
                <div class="feat-icon orange">👁️</div>
                <h3>预览数据</h3>
                <p>仅加载选中字段的前N行，快速验证数据内容</p>
            </div>
            <div class="feat">
                <div class="feat-icon purple">🚀</div>
                <h3>全量导出</h3>
                <p>加载全量数据并分页浏览，支持导出CSV/JSON</p>
            </div>
        </div>

        <div class="start-area">
            <button class="cta-btn" id="startBtn" onclick="startWorkflow()">
                🚀 选择文件并开始分析
            </button>
            <p style="color:var(--text3);font-size:13px;margin-top:14px">请先在顶部选择一个CSV文件，然后点击开始</p>
        </div>
    </div>

    <div class="workflow" id="workflowView">
        <div class="progress-bar">
            <div class="prog-step">
                <div class="prog-node active" id="pnode0"><span>1</span></div>
                <div class="prog-line" id="pline0"></div>
            </div>
            <div class="prog-step">
                <div class="prog-node" id="pnode1"><span>2</span></div>
                <div class="prog-line" id="pline1"></div>
            </div>
            <div class="prog-step">
                <div class="prog-node" id="pnode2"><span>3</span></div>
                <div class="prog-line" id="pline2"></div>
            </div>
            <div class="prog-step">
                <div class="prog-node" id="pnode3"><span>4</span></div>
            </div>
        </div>
        <div class="prog-labels">
            <div class="prog-label active" id="plabel0">扫描字段</div>
            <div class="prog-label" id="plabel1">选择字段</div>
            <div class="prog-label" id="plabel2">预览数据</div>
            <div class="prog-label" id="plabel3">全量展示</div>
        </div>

        <div class="step-panel visible" id="step0">
            <div class="card">
                <div class="card-header">
                    <div class="card-title">
                        <div class="icon" style="background:var(--blue-bg)">🔍</div>
                        扫描文件字段
                    </div>
                </div>
                <div class="tip-box">
                    <span class="tip-icon">💡</span>
                    <div>这是<strong>第一步</strong>：系统将读取CSV文件的表头信息（不会加载全部数据），分析每个字段的数据类型和示例值。<br>请确认顶部已选择了正确的文件，然后点击扫描。</div>
                </div>
                <button class="btn btn-primary btn-lg" id="scanBtn" onclick="scanFields()">🔍 开始扫描字段</button>
            </div>
            <div id="scanResult" style="display:none">
                <div class="stats" id="scanStats"></div>
                <div class="card">
                    <div class="card-header">
                        <div class="card-title">📋 字段详情一览</div>
                    </div>
                    <div class="table-wrap">
                        <table id="fieldTable">
                            <thead><tr><th style="width:50px">#</th><th>字段名</th><th>数据类型</th><th>示例值</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                </div>
                <div class="nav-row">
                    <div></div>
                    <button class="btn btn-success btn-lg" onclick="goStep(1)">下一步：选择字段 →</button>
                </div>
            </div>
        </div>

        <div class="step-panel" id="step1">
            <div class="card">
                <div class="card-header">
                    <div class="card-title">
                        <div class="icon" style="background:var(--green-bg)">✅</div>
                        选择目标字段
                    </div>
                    <span class="badge" id="selectedCount">已选 <strong>0</strong> 个字段</span>
                </div>
                <div class="tip-box">
                    <span class="tip-icon">💡</span>
                    <div>这是<strong>第二步</strong>：点击字段卡片来选择/取消选择。后续的预览和全量加载<strong>只会读取你选中的字段</strong>，可以大幅提升速度。支持搜索和按数据类型筛选。</div>
                </div>
                <div class="toolbar">
                    <input class="search-box" placeholder="搜索字段名..." oninput="filterFields(this.value)">
                    <div class="type-tabs" id="typeTabs"></div>
                </div>
                <div class="toolbar">
                    <button class="btn btn-ghost" onclick="selectAll()">全选</button>
                    <button class="btn btn-ghost" onclick="deselectAll()">全不选</button>
                    <button class="btn btn-ghost" onclick="invertSelection()">反选</button>
                </div>
                <div class="field-grid" id="fieldGrid"></div>
            </div>
            <div class="nav-row">
                <button class="btn btn-ghost" onclick="goStep(0)">← 返回扫描</button>
                <button class="btn btn-success btn-lg" id="toPreviewBtn" onclick="goStep(2)">下一步：预览数据 →</button>
            </div>
        </div>

        <div class="step-panel" id="step2">
            <div class="card">
                <div class="card-header">
                    <div class="card-title">
                        <div class="icon" style="background:var(--orange-bg)">👁️</div>
                        预览部分数据
                    </div>
                </div>
                <div class="tip-box">
                    <span class="tip-icon">💡</span>
                    <div>这是<strong>第三步</strong>：预览只会加载选中字段的<strong>前N行数据</strong>，方便你快速查看内容是否正确，而无需等待全量加载。</div>
                </div>
                <div class="input-row">
                    <label>显示行数：</label>
                    <input type="number" class="input-sm" id="previewRows" value="20" min="1" max="500">
                    <label style="color:var(--text3)">行（1~500）</label>
                    <button class="btn btn-primary" onclick="loadPreview()">加载预览</button>
                </div>
                <div id="previewArea"></div>
            </div>
            <div class="nav-row">
                <button class="btn btn-ghost" onclick="goStep(1)">← 返回选择</button>
                <button class="btn btn-success btn-lg" onclick="goStep(3)">下一步：全量展示 →</button>
            </div>
        </div>

        <div class="step-panel" id="step3">
            <div class="card">
                <div class="card-header">
                    <div class="card-title">
                        <div class="icon" style="background:var(--purple-bg)">🚀</div>
                        全量数据展示
                    </div>
                </div>
                <div class="tip-box">
                    <span class="tip-icon">⚠️</span>
                    <div>这是<strong>最后一步</strong>：系统将加载选中字段的<strong>全部数据</strong>。大文件可能需要较长时间，请耐心等待。加载完成后可分页浏览并导出。</div>
                </div>
                <button class="btn btn-primary btn-lg" id="fullBtn" onclick="loadFull()">🚀 加载全量数据</button>
                <div id="fullArea"></div>
            </div>
            <div class="nav-row">
                <button class="btn btn-ghost" onclick="goStep(2)">← 返回预览</button>
                <button class="btn btn-ghost" onclick="backToWelcome()">返回首页</button>
            </div>
        </div>
    </div>
</div>

<div class="toast" id="toast"></div>

<script>
let state = {
    fields: [],
    selectedFields: new Set(),
    filename: "",
    totalRows: 0,
    currentStep: -1,
    scanned: false,
    fullData: null,
    fullPage: 0,
    fullPageSize: 100,
    typeFilter: "all"
};

const $ = id => document.getElementById(id);

async function api(url) {
    const r = await fetch(url);
    return r.json();
}

function esc(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
}

function toast(msg, isError) {
    const t = $("toast");
    t.textContent = msg;
    t.className = "toast show" + (isError ? " error" : "");
    setTimeout(() => t.className = "toast", 2800);
}

function dtypeClass(dtype) {
    if (dtype.includes("int") || dtype.includes("float")) return "dtype-num";
    if (dtype === "object") return "dtype-text";
    if (dtype === "bool") return "dtype-bool";
    return "dtype-other";
}

function dtypeLabel(dtype) {
    if (dtype.includes("int")) return "整数";
    if (dtype.includes("float")) return "小数";
    if (dtype === "object") return "文本";
    if (dtype === "bool") return "布尔";
    return dtype;
}

function dtypeCategory(dtype) {
    if (dtype.includes("int") || dtype.includes("float")) return "numeric";
    if (dtype === "object") return "text";
    return "other";
}

async function loadFiles() {
    const data = await api("/api/files");
    const sel = $("fileSelect");
    sel.innerHTML = '<option value="">请选择CSV文件...</option>';
    data.files.forEach(f => {
        const opt = document.createElement("option");
        opt.value = f.name;
        opt.textContent = f.name + "  (" + f.size_text + ")";
        sel.appendChild(opt);
    });
    if (data.files.length > 0) {
        sel.value = data.files[0].name;
        $("fileHint").textContent = "共 " + data.files.length + " 个文件";
    }
}

function startWorkflow() {
    const f = $("fileSelect").value;
    if (!f) { toast("请先在顶部选择一个CSV文件", true); return; }
    $("welcomeView").style.display = "none";
    $("workflowView").classList.add("active");
    state.currentStep = 0;
    updateProgress();
}

function backToWelcome() {
    $("workflowView").classList.remove("active");
    $("welcomeView").style.display = "";
    state.currentStep = -1;
}

function goStep(n) {
    if (n === 1 && !state.scanned) { toast("请先完成字段扫描", true); return; }
    if (n === 2 && state.selectedFields.size === 0) { toast("请至少选择一个字段", true); return; }
    if (n === 3 && !state.scanned) { toast("请先完成前面的步骤", true); return; }

    document.querySelectorAll(".step-panel").forEach(p => p.classList.remove("visible"));
    $("step" + n).classList.add("visible");
    state.currentStep = n;
    updateProgress();

    if (n === 1) renderFieldGrid();
}

function updateProgress() {
    for (let i = 0; i < 4; i++) {
        const node = $("pnode" + i);
        const label = $("plabel" + i);
        node.className = "prog-node";
        label.className = "prog-label";
        if (i < state.currentStep) {
            node.classList.add("done");
        } else if (i === state.currentStep) {
            node.classList.add("active");
            label.classList.add("active");
        }
    }
    for (let i = 0; i < 3; i++) {
        const line = $("pline" + i);
        line.className = "prog-line";
        if (i < state.currentStep) line.classList.add("done");
    }
}

async function scanFields() {
    const filename = $("fileSelect").value;
    if (!filename) { toast("请先选择文件", true); return; }

    $("scanBtn").disabled = true;
    $("scanBtn").innerHTML = '<div class="spinner" style="width:18px;height:18px;border-width:2px"></div> 扫描中...';

    const data = await api("/api/scan/" + encodeURIComponent(filename));
    $("scanBtn").disabled = false;
    $("scanBtn").textContent = "🔍 开始扫描字段";

    if (data.error) { toast(data.error, true); return; }

    state.fields = data.fields;
    state.totalRows = data.total_rows;
    state.filename = data.filename;
    state.selectedFields = new Set(data.fields.map(f => f.name));
    state.scanned = true;

    const numCount = data.fields.filter(f => dtypeCategory(f.dtype) === "numeric").length;
    const textCount = data.fields.filter(f => dtypeCategory(f.dtype) === "text").length;
    const otherCount = data.fields.length - numCount - textCount;

    $("scanStats").innerHTML =
        '<div class="stat"><div class="stat-val">' + data.total_cols + '</div><div class="stat-label">总字段数</div></div>' +
        '<div class="stat"><div class="stat-val">' + data.total_rows.toLocaleString() + '</div><div class="stat-label">总行数</div></div>' +
        '<div class="stat"><div class="stat-val">' + numCount + '</div><div class="stat-label">数值型字段</div></div>' +
        '<div class="stat"><div class="stat-val">' + textCount + '</div><div class="stat-label">文本型字段</div></div>';

    const tbody = $("fieldTable").querySelector("tbody");
    tbody.innerHTML = "";
    data.fields.forEach((f, i) => {
        const tr = document.createElement("tr");
        tr.innerHTML = '<td style="color:var(--text3)">' + (i + 1) + '</td><td style="font-weight:600">' + esc(f.name) + '</td><td><span class="field-dtype ' + dtypeClass(f.dtype) + '">' + dtypeLabel(f.dtype) + '</span></td><td style="color:var(--text2)">' + esc(f.sample || "(空)") + '</td>';
        tbody.appendChild(tr);
    });

    $("scanResult").style.display = "block";
    toast("扫描完成！发现 " + data.total_cols + " 个字段，共 " + data.total_rows.toLocaleString() + " 行");
}

function buildTypeTabs() {
    const types = { all: "全部" };
    state.fields.forEach(f => {
        const cat = dtypeCategory(f.dtype);
        if (!types[cat]) types[cat] = cat === "numeric" ? "数值" : cat === "text" ? "文本" : "其他";
    });
    const counts = { all: state.fields.length };
    state.fields.forEach(f => {
        const cat = dtypeCategory(f.dtype);
        counts[cat] = (counts[cat] || 0) + 1;
    });

    const container = $("typeTabs");
    container.innerHTML = "";
    Object.keys(types).forEach(key => {
        const btn = document.createElement("button");
        btn.className = "type-tab" + (state.typeFilter === key ? " active" : "");
        btn.innerHTML = types[key] + ' <span class="count">' + counts[key] + '</span>';
        btn.onclick = () => { state.typeFilter = key; buildTypeTabs(); renderFieldGrid(); };
        container.appendChild(btn);
    });
}

function renderFieldGrid() {
    buildTypeTabs();
    const grid = $("fieldGrid");
    grid.innerHTML = "";
    const q = ($(".search-box")?.value || "").toLowerCase();

    state.fields.forEach(f => {
        if (state.typeFilter !== "all" && dtypeCategory(f.dtype) !== state.typeFilter) return;
        if (q && !f.name.toLowerCase().includes(q)) return;

        const card = document.createElement("div");
        card.className = "field-card" + (state.selectedFields.has(f.name) ? " selected" : "");
        card.dataset.name = f.name.toLowerCase();
        card.innerHTML =
            '<div class="field-check">' + (state.selectedFields.has(f.name) ? '✓' : '') + '</div>' +
            '<div>' +
                '<div class="field-name">' + esc(f.name) + '</div>' +
                '<div class="field-meta">' +
                    '<span class="field-dtype ' + dtypeClass(f.dtype) + '">' + dtypeLabel(f.dtype) + '</span>' +
                    '<span style="color:var(--text3)">' + esc((f.sample || "").substring(0, 25)) + '</span>' +
                '</div>' +
            '</div>';
        card.onclick = () => {
            if (state.selectedFields.has(f.name)) state.selectedFields.delete(f.name);
            else state.selectedFields.add(f.name);
            card.classList.toggle("selected");
            const check = card.querySelector(".field-check");
            check.textContent = state.selectedFields.has(f.name) ? "✓" : "";
            updateSelectedCount();
        };
        grid.appendChild(card);
    });
    updateSelectedCount();
}

function updateSelectedCount() {
    $("selectedCount").innerHTML = '已选 <strong>' + state.selectedFields.size + '</strong> / ' + state.fields.length + ' 个字段';
}

function filterFields(q) {
    state.typeFilter = "all";
    buildTypeTabs();
    renderFieldGrid();
}

function selectAll() { state.fields.forEach(f => state.selectedFields.add(f.name)); renderFieldGrid(); }
function deselectAll() { state.selectedFields.clear(); renderFieldGrid(); }
function invertSelection() {
    state.fields.forEach(f => {
        if (state.selectedFields.has(f.name)) state.selectedFields.delete(f.name);
        else state.selectedFields.add(f.name);
    });
    renderFieldGrid();
}

async function loadPreview() {
    if (state.selectedFields.size === 0) { toast("请至少选择一个字段", true); return; }
    const rows = parseInt($("previewRows").value) || 20;
    const cols = JSON.stringify([...state.selectedFields]);
    const area = $("previewArea");
    area.innerHTML = '<div class="loading"><div class="spinner"></div><p style="margin-top:14px">正在加载预览数据...</p></div>';

    const data = await api("/api/preview/" + encodeURIComponent(state.filename) + "?cols=" + encodeURIComponent(cols) + "&rows=" + rows);
    if (data.error) { area.innerHTML = '<p style="color:var(--red)">' + esc(data.error) + '</p>'; return; }

    const summary = document.createElement("div");
    summary.className = "stats";
    summary.style.marginBottom = "16px";
    summary.innerHTML =
        '<div class="stat"><div class="stat-val">' + data.row_count + '</div><div class="stat-label">预览行数</div></div>' +
        '<div class="stat"><div class="stat-val">' + data.columns.length + '</div><div class="stat-label">显示字段</div></div>';
    area.innerHTML = "";
    area.appendChild(summary);

    renderTable(area, data.columns, data.rows);
    toast("预览加载完成，共 " + data.row_count + " 行");
}

async function loadFull() {
    if (state.selectedFields.size === 0) { toast("请至少选择一个字段", true); return; }
    const cols = JSON.stringify([...state.selectedFields]);
    const area = $("fullArea");
    $("fullBtn").disabled = true;
    $("fullBtn").innerHTML = '<div class="spinner" style="width:18px;height:18px;border-width:2px"></div> 加载中...';
    area.innerHTML = '<div class="loading"><div class="spinner"></div><p style="margin-top:14px">正在加载全量数据，请稍候...</p></div>';

    const data = await api("/api/full/" + encodeURIComponent(state.filename) + "?cols=" + encodeURIComponent(cols));
    $("fullBtn").disabled = false;
    $("fullBtn").textContent = "🚀 加载全量数据";

    if (data.error) { area.innerHTML = '<p style="color:var(--red)">' + esc(data.error) + '</p>'; return; }

    state.fullData = data;
    state.fullPage = 0;
    renderFullArea();
    toast("全量数据加载完成，共 " + data.row_count.toLocaleString() + " 行");
}

function renderFullArea() {
    const d = state.fullData;
    const area = $("fullArea");
    const ps = state.fullPageSize;
    const totalPages = Math.ceil(d.row_count / ps);
    const pageRows = d.rows.slice(state.fullPage * ps, (state.fullPage + 1) * ps);

    const stats = document.createElement("div");
    stats.className = "stats";
    stats.innerHTML =
        '<div class="stat"><div class="stat-val">' + d.row_count.toLocaleString() + '</div><div class="stat-label">总行数</div></div>' +
        '<div class="stat"><div class="stat-val">' + d.columns.length + '</div><div class="stat-label">字段数</div></div>' +
        '<div class="stat"><div class="stat-val">' + totalPages + '</div><div class="stat-label">总页数</div></div>';

    area.innerHTML = "";
    area.appendChild(stats);
    renderTable(area, d.columns, pageRows);

    const pager = document.createElement("div");
    pager.className = "pagination";
    pager.innerHTML =
        '<button class="btn btn-ghost" onclick="fullPage(-1)" ' + (state.fullPage === 0 ? "disabled" : "") + '>← 上一页</button>' +
        '<span class="page-info">第 ' + (state.fullPage + 1) + ' / ' + totalPages + ' 页（共 ' + d.row_count.toLocaleString() + ' 行）</span>' +
        '<button class="btn btn-ghost" onclick="fullPage(1)" ' + (state.fullPage >= totalPages - 1 ? "disabled" : "") + '>下一页 →</button>';
    area.appendChild(pager);

    const exportBar = document.createElement("div");
    exportBar.className = "export-bar";
    exportBar.innerHTML =
        '<button class="btn btn-primary" onclick="exportCSV()">📥 导出 CSV</button>' +
        '<button class="btn btn-ghost" onclick="exportJSON()">📥 导出 JSON</button>';
    area.appendChild(exportBar);
}

function fullPage(delta) {
    state.fullPage += delta;
    renderFullArea();
}

function renderTable(container, columns, rows) {
    const wrap = document.createElement("div");
    wrap.className = "table-wrap";
    let html = "<table><thead><tr>";
    columns.forEach(c => html += "<th>" + esc(c) + "</th>");
    html += "</tr></thead><tbody>";
    rows.forEach(row => {
        html += "<tr>";
        row.forEach(cell => html += "<td>" + esc(String(cell ?? "")) + "</td>");
        html += "</tr>";
    });
    html += "</tbody></table>";
    wrap.innerHTML = html;
    container.appendChild(wrap);
}

function exportCSV() {
    const d = state.fullData;
    let csv = d.columns.map(c => '"' + c + '"').join(",") + "\n";
    d.rows.forEach(row => {
        csv += row.map(cell => `"${String(cell ?? "").replace(/"/g,'""')}"`).join(",") + "\n";
    });
    download(csv, `export_${state.filename}`, "text/csv");
}

function exportJSON() {
    const d = state.fullData;
    const arr = d.rows.map(row => {
        const obj = {};
        d.columns.forEach((c, i) => obj[c] = row[i]);
        return obj;
    });
    download(JSON.stringify(arr, null, 2), `export_${state.filename.replace('.csv','.json')}`, "application/json");
}

function download(content, filename, mime) {
    const blob = new Blob(["\uFEFF" + content], { type: mime + ";charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
    toast("导出成功！");
}

function esc(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
}

function goStep(n) {
    if (n > 0 && state.fields.length === 0) { toast("请先扫描字段", true); return; }
    if (n > 1 && state.selectedFields.size === 0) { toast("请至少选择一个字段", true); return; }

    state.currentStep = n;
    document.querySelectorAll(".panel").forEach((p, i) => p.classList.toggle("visible", i === n));
    document.querySelectorAll(".step-item").forEach((s, i) => {
        s.classList.toggle("active", i === n);
        if (i < n) s.classList.add("done");
    });

    if (n === 1) renderFieldGrid();
}

loadFiles();
</script>
</body>
</html>"""


def main():
    port = 8600
    for p in range(8600, 8620):
        import socket
        s = socket.socket()
        try:
            s.bind(("0.0.0.0", p))
            s.close()
            port = p
            break
        except OSError:
            s.close()

    server = HTTPServer(("0.0.0.0", port), Handler)
    url = f"http://localhost:{port}"
    print(f"\n🚀 CSV 字段分析工具已启动")
    print(f"🌐 访问地址: {url}")
    print(f"⚡ 按 Ctrl+C 停止\n")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✅ 服务器已停止")
        server.server_close()


if __name__ == "__main__":
    main()
