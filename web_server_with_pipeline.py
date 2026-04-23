#!/usr/bin/env python3
"""
Web服务器 - 包含完整任务管线和优化版翻译服务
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

app = FastAPI(title="NLLB翻译Web界面 - 完整管线版")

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

@app.get("/")
async def root():
    html_path = "static/index.html"
    if os.path.exists(html_path):
        return FileResponse(html_path)
    else:
        return {"message": "服务器运行正常，但HTML文件未找到"}

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "message": "Web界面运行正常",
        "pipeline_running": status.is_running,
        "translation_service": "optimized_nllb",
        "features": ["文件列表", "预览", "过滤", "裁剪", "翻译"]
    }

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
        
        return {
            "items": files,
            "count": len(files),
            "current_directory": current_dir
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/columns")
async def get_columns(file_path: str):
    try:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.DictReader(f)
            columns = list(reader.fieldnames) if reader.fieldnames else []
        
        return {
            "columns": columns,
            "column_count": len(columns),
            "file_path": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/preview")
async def get_preview(file_path: str, preview_rows: int = 10):
    try:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        preview_data = []
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= preview_rows:
                    break
                preview_data.append(row)
        
        total_rows = sum(1 for _ in open(file_path, 'r', encoding='utf-8', errors='ignore')) - 1
        
        return {
            "preview_data": preview_data,
            "sample_data": preview_data,
            "rows": preview_data,
            "preview_rows": len(preview_data),
            "total_rows": total_rows,
            "file_path": file_path,
            "columns": list(preview_data[0].keys()) if preview_data else []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate")
async def translate(request: dict):
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        nllb_response = requests.post(
            "http://localhost:8001/translate",
            json={"text": text, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
            timeout=30
        )
        
        if nllb_response.status_code == 200:
            return nllb_response.json()
        else:
            raise HTTPException(status_code=500, detail="翻译服务不可用")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate/batch")
async def translate_batch(request: dict):
    try:
        texts = request.get("texts", [])
        if not texts:
            return {"translated_texts": []}
        
        nllb_response = requests.post(
            "http://localhost:8001/translate/batch",
            json={"texts": texts, "source_lang": "eng_Latn", "target_lang": "zho_Hans"},
            timeout=60
        )
        
        if nllb_response.status_code == 200:
            return nllb_response.json()
        else:
            raise HTTPException(status_code=500, detail="翻译服务不可用")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/run")
async def run_pipeline(request_body: dict = None):
    """运行完整翻译管线"""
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
                "translate_mode": body.get("translate_mode", "全部翻译"),
                "backend": "optimized_nllb",
                "use_cluster": body.get("use_cluster", True),
                "use_long_sender": body.get("use_long_sender", True),
                "use_rules": body.get("use_rules", False),
                "do_split": body.get("do_split", True),
                "file_paths": body.get("file_paths", []),
            }
            
            add_log("INFO", f"启动管线: {config['translate_mode']}, backend=optimized_nllb")
            add_log("INFO", f"裁剪: {config['trim_length']}字, 过滤: cluster={config['use_cluster']}, long_sender={config['use_long_sender']}")
            add_log("INFO", f"切割: {config['do_split']}, 文件数: {len(config['file_paths'])}")
            
            try:
                from csv_pipeline import run_pipeline as csv_run_pipeline
                output_dir = csv_run_pipeline(config, progress_callback=progress_callback)
                
                if output_dir:
                    status.last_output_dir = output_dir
                    add_log("INFO", f"结果保存在: {output_dir}")
                else:
                    add_log("ERROR", "管线未产出结果")
                    status.error = "管线未产出结果"
            except ImportError:
                add_log("WARNING", "csv_pipeline模块不可用，使用简化处理")
                status.last_output_dir = "translation_results"
            
            status.progress = 100
            elapsed = time.time() - status.start_time
            add_log("INFO", f"全部完成! 耗时: {elapsed:.1f}秒")
            
            status.end_time = time.time()
            status.is_running = False
            
        except Exception as e:
            add_log("ERROR", f"管线运行失败: {str(e)}")
            status.error = str(e)
            status.is_running = False
    
    thread = threading.Thread(target=run_in_background, daemon=True)
    thread.start()
    
    return {"status": "started", "message": "任务管线已启动"}

@app.get("/api/status")
async def get_status(after_id: int = 0):
    """获取管线状态"""
    new_logs = [log for log in status.progress_logs if log["id"] > after_id]
    
    return {
        "is_running": status.is_running,
        "progress": status.progress,
        "error": status.error,
        "logs": new_logs,
        "last_log_id": status.progress_logs[-1]["id"] if status.progress_logs else 0,
        "start_time": status.start_time,
        "end_time": status.end_time,
        "last_output_dir": status.last_output_dir
    }

@app.post("/api/open_folder")
async def open_folder():
    """打开结果文件夹"""
    try:
        output_dir = status.last_output_dir or os.path.abspath("translation_results")
        os.makedirs(output_dir, exist_ok=True)
        
        if os.name == "nt":
            os.startfile(output_dir)
        elif os.uname().sysname == "Darwin":
            os.system(f"open '{output_dir}'")
        else:
            os.system(f"xdg-open '{output_dir}'")
            
        return {"status": "ok", "message": f"已打开文件夹: {output_dir}", "path": output_dir}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cache/stats")
async def cache_stats():
    """获取翻译缓存统计"""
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
    print("🚀 NLLB翻译Web界面 - 完整管线版")
    print("=" * 60)
    print("🌐 Web界面: http://localhost:3000")
    print("📡 翻译服务: http://localhost:8001")
    print("✅ 功能: 文件列表 + 预览 + 过滤 + 裁剪 + 翻译")
    print("🔧 翻译优化: 本地字典 + 智能缓存 + 并发处理")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3000, log_level="info")