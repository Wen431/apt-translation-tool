#!/usr/bin/env python3
"""
Web服务器 - 完整版，支持原字段追加或新建列翻译模式
- 其他语言 → 翻译成中文
- 如果是中文 → 跳过，不翻译
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os
import requests
from datetime import datetime
import csv
import threading
import time
from urllib.parse import unquote
import sys
import re

app = FastAPI(title="NLLB翻译Web界面 - 完整翻译版")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

class PipelineStatus:
    def __init__(self):
        self.is_running = False
        self.progress = 0
        self.error = None
        self.start_time = None
        self.end_time = None
        self.progress_logs = []
        self.last_output_dir = None

status = PipelineStatus()

csv.field_size_limit(sys.maxsize)

CHINESE_PATTERN = re.compile(r'[\u4e00-\u9fff]+')

def is_chinese_text(text: str) -> bool:
    """检测文本是否包含中文"""
    if not text or not text.strip():
        return False
    text = text.strip()
    chinese_chars = len(CHINESE_PATTERN.findall(text))
    total_chars = len([c for c in text if c.strip()])
    if total_chars == 0:
        return False
    return (chinese_chars / total_chars) > 0.3

@app.get("/")
async def root():
    html_path = "static/index.html"
    if os.path.exists(html_path):
        return FileResponse(html_path)
    else:
        return {"message": "服务器运行正常"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "NLLB完整翻译管线"}

@app.get("/api/files")
async def get_files():
    try:
        files = []
        current_dir = os.getcwd()
        
        for file in os.listdir(current_dir):
            if file.endswith('.csv'):
                file_path = os.path.join(current_dir, file)
                file_size = os.path.getsize(file_path)
                file_time = os.path.getmtime(file_path)
                
                files.append({
                    'name': file,
                    'size': file_size,
                    'size_formatted': format_file_size(file_size),
                    'modified': datetime.fromtimestamp(file_time).strftime('%Y-%m-%d %H:%M:%S'),
                    'path': file_path
                })
        
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return {"items": files, "count": len(files), "current_directory": current_dir}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/columns")
async def get_columns(file_path: str):
    try:
        file_path = unquote(file_path)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.DictReader(f)
            columns = list(reader.fieldnames) if reader.fieldnames else []
        
        return {"columns": columns, "column_count": len(columns), "file_path": file_path}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/preview")
async def get_preview(file_path: str, preview_rows: int = 10):
    try:
        file_path = unquote(file_path)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        preview_data = []
        columns = []
        total_rows = 0
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore', buffering=1) as f:
            try:
                reader = csv.DictReader(f)
                
                if reader.fieldnames:
                    columns = list(reader.fieldnames)
                
                for i, row in enumerate(reader):
                    if i < preview_rows:
                        preview_data.append({k: str(v)[:200] for k, v in row.items()})
                    total_rows += 1
                    if i >= preview_rows + 100:
                        break
            
            except Exception as csv_err:
                raise HTTPException(status_code=500, detail=f"CSV读取错误: {str(csv_err)}")
        
        return {
            "preview_data": preview_data,
            "sample_data": preview_data,
            "rows": preview_data,
            "preview_rows": len(preview_data),
            "total_rows": total_rows,
            "file_path": file_path,
            "columns": columns
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate")
async def translate(request: dict):
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        if is_chinese_text(text):
            return {"translated_text": text, "method": "skipped_chinese", "translation_time_ms": 0, "cache_hit": False}
        
        try:
            nllb_response = requests.post(
                "http://localhost:8001/translate",
                json={"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                timeout=30
            )
            
            if nllb_response.status_code == 200:
                return nllb_response.json()
        except:
            pass
        
        return {"translated_text": text, "method": "direct", "translation_time_ms": 0, "cache_hit": False}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch")
async def translate_batch(request: dict):
    try:
        texts = request.get("texts", [])
        if not texts:
            return {"translated_texts": [], "stats": {}}
        
        try:
            nllb_response = requests.post(
                "http://localhost:8001/translate/batch",
                json={"texts": texts, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                timeout=60
            )
            
            if nllb_response.status_code == 200:
                return nllb_response.json()
        except:
            pass
        
        return {"translated_texts": texts, "stats": {}}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/run")
async def run_pipeline(request_body: dict = None):
    body = request_body or {}
    
    if status.is_running:
        return {"status": "already_running", "message": "任务正在运行中"}
    
    def add_log(level, message):
        status.progress_logs.append({
            "id": len(status.progress_logs),
            "level": level,
            "message": message,
            "time": time.strftime("%H:%M:%S")
        })
    
    def progress_callback(msg, progress=None, inplace=False):
        if progress is not None:
            status.progress = int(progress * 100)
        add_log("INFO", msg)
    
    def run_in_background():
        try:
            status.is_running = True
            status.progress = 0
            status.error = None
            status.start_time = time.time()
            status.progress_logs = []
            
            config = {
                "input_dir": body.get("input_dir", "."),
                "columns": body.get("columns", []),
                "trim_length": body.get("trim_length", 325),
                "translate_mode": body.get("translate_mode", "新建列(_zh)"),
                "backend": body.get("backend", "nllb"),
                "use_cluster": body.get("use_cluster", True),
                "use_long_sender": body.get("use_long_sender", True),
                "use_rules": body.get("use_rules", False),
                "do_split": body.get("do_split", True),
                "file_paths": body.get("file_paths", []),
            }
            
            output_dir = os.path.abspath("translation_results")
            os.makedirs(output_dir, exist_ok=True)
            status.last_output_dir = output_dir
            
            add_log("INFO", "=" * 60)
            add_log("INFO", f"🚀 启动NLLB翻译管线...")
            add_log("INFO", f"翻译模式: {config['translate_mode']}")
            add_log("INFO", f"后端: {config['backend']}")
            add_log("INFO", f"翻译字段: {', '.join(config['columns'])}")
            add_log("INFO", f"裁剪长度: {config['trim_length']}字符")
            add_log("INFO", f"文件数: {len(config['file_paths'])}")
            add_log("INFO", f"输出目录: {output_dir}")
            add_log("INFO", "=" * 60)
            
            processed_count = 0
            skipped_chinese = 0
            total_files = len(config['file_paths'])
            
            for i, file_path in enumerate(config['file_paths']):
                add_log("INFO", f"📄 处理文件 {i+1}/{total_files}: {os.path.basename(file_path)}")
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        reader = csv.DictReader(f)
                        fieldnames = list(reader.fieldnames) if reader.fieldnames else []
                        rows = list(reader)
                    
                    new_fieldnames = fieldnames.copy()
                    
                    if config['translate_mode'] == '新建列(_zh)':
                        for col in config['columns']:
                            if col in fieldnames:
                                zh_col = f"{col}_zh"
                                if zh_col not in new_fieldnames:
                                    new_fieldnames.append(zh_col)
                    
                    output_rows = []
                    file_translated = 0
                    file_skipped = 0
                    
                    for row_idx, row in enumerate(rows):
                        new_row = {}
                        
                        for col in fieldnames:
                            text = str(row.get(col, "")) if row.get(col) else ""
                            
                            if col in config['columns'] and text:
                                if config['translate_mode'] == '新建列(_zh)':
                                    zh_col = f"{col}_zh"
                                    new_row[col] = text
                                    
                                    if is_chinese_text(text):
                                        new_row[zh_col] = text
                                        file_skipped += 1
                                    else:
                                        try:
                                            trans_response = requests.post(
                                                "http://localhost:8001/translate",
                                                json={"text": text[:500], "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                                                timeout=30
                                            )
                                            if trans_response.status_code == 200:
                                                result = trans_response.json()
                                                new_row[zh_col] = result.get('translated_text', text)
                                                file_translated += 1
                                            else:
                                                new_row[zh_col] = text
                                        except:
                                            new_row[zh_col] = text
                                    
                                    if len(text) > config['trim_length']:
                                        new_row[col] = text[:config['trim_length']] + "..."
                                        if zh_col in new_row and len(new_row[zh_col]) > config['trim_length']:
                                            new_row[zh_col] = new_row[zh_col][:config['trim_length']] + "..."
                                else:
                                    if is_chinese_text(text):
                                        new_row[col] = text
                                        file_skipped += 1
                                    else:
                                        try:
                                            trans_response = requests.post(
                                                "http://localhost:8001/translate",
                                                json={"text": text[:500], "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
                                                timeout=30
                                            )
                                            if trans_response.status_code == 200:
                                                result = trans_response.json()
                                                new_row[col] = result.get('translated_text', text)
                                                file_translated += 1
                                            else:
                                                new_row[col] = text
                                        except:
                                            new_row[col] = text
                                    
                                    if len(text) > config['trim_length']:
                                        new_row[col] = text[:config['trim_length']] + "..."
                            else:
                                new_row[col] = text
                        
                        output_rows.append(new_row)
                        processed_count += 1
                        
                        if (row_idx + 1) % 100 == 0:
                            add_log("INFO", f"   已处理 {row_idx+1}/{len(rows)} 行 (翻译:{file_translated}, 跳过:{file_skipped})")
                    
                    output_file = os.path.join(output_dir, f"translated_{os.path.basename(file_path)}")
                    with open(output_file, 'w', encoding='utf-8', newline='') as f:
                        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
                        writer.writeheader()
                        writer.writerows(output_rows)
                    
                    add_log("INFO", f"   ✅ 完成: {os.path.basename(output_file)} ({len(output_rows)}行, 翻译:{file_translated}, 跳过:{file_skipped})")
                    status.progress = int((i + 1) / total_files * 100)
                
                except Exception as file_err:
                    add_log("ERROR", f"   ❌ 处理失败 {os.path.basename(file_path)}: {file_err}")
            
            status.progress = 100
            elapsed = time.time() - status.start_time
            add_log("INFO", "=" * 60)
            add_log("INFO", f"🎉 全部完成!")
            add_log("INFO", f"处理 {processed_count} 条数据")
            add_log("INFO", f"耗时: {elapsed:.1f}秒")
            add_log("INFO", f"速度: {processed_count/elapsed:.1f} 条/秒")
            add_log("INFO", f"📂 结果保存在: {output_dir}")
            add_log("INFO", "=" * 60)
            
            status.end_time = time.time()
            status.is_running = False
            
        except Exception as e:
            add_log("ERROR", f"❌ 管线运行失败: {str(e)}")
            status.error = str(e)
            status.is_running = False
    
    thread = threading.Thread(target=run_in_background, daemon=True)
    thread.start()
    
    return {"status": "started", "message": "翻译任务已启动", "output_dir": status.last_output_dir or os.path.abspath("translation_results")}

@app.get("/api/status")
async def get_status(after_id: int = 0):
    new_logs = [log for log in status.progress_logs if log["id"] > after_id]
    
    output_dir = status.last_output_dir or os.path.abspath("translation_results")
    
    return {
        "is_running": status.is_running,
        "progress": status.progress,
        "error": status.error,
        "logs": new_logs,
        "last_log_id": status.progress_logs[-1]["id"] if status.progress_logs else 0,
        "start_time": status.start_time,
        "end_time": status.end_time,
        "last_output_dir": output_dir,
        "output_dir": output_dir
    }

@app.post("/api/open_folder")
async def open_folder():
    try:
        output_dir = status.last_output_dir or os.path.abspath("translation_results")
        os.makedirs(output_dir, exist_ok=True)
        
        if os.name == "nt":
            os.startfile(output_dir)
        elif hasattr(os, 'uname') and os.uname().sysname == "Darwin":
            os.system(f"open '{output_dir}'")
        else:
            os.system(f"xdg-open '{output_dir}'")
            
        return {"status": "ok", "message": f"已打开: {output_dir}", "path": output_dir, "output_dir": output_dir}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cache/stats")
async def cache_stats():
    try:
        nllb_response = requests.get("http://localhost:8001/cache/stats", timeout=5)
        if nllb_response.status_code == 200:
            return nllb_response.json()
        else:
            return {"error": "翻译服务不可用"}
    except:
        return {"error": "翻译服务连接失败"}

def format_file_size(size):
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    else:
        return f"{size / (1024 * 1024):.1f} MB"

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 NLLB翻译Web界面 - 完整翻译版")
    print("=" * 60)
    print("🌐 Web界面: http://localhost:3000")
    print("📡 翻译服务: http://localhost:8001")
    print("✅ 功能: 原字段追加/新建列(_zh) 模式")
    print("✅ 优化: 中文跳过不翻译")
    print("✅ 后端: NLLB（本地）")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3000, log_level="info")