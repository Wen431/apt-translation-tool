#!/usr/bin/env python3
"""
启动Web界面 - 使用优化版NLLB翻译服务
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

app = FastAPI(title="NLLB翻译Web界面")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    """返回主HTML页面"""
    html_path = "static/index.html"
    if os.path.exists(html_path):
        return FileResponse(html_path)
    else:
        return {"message": "服务器运行正常，但HTML文件未找到"}

@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok", "message": "Web界面运行正常"}

@app.get("/api/files")
async def get_files():
    """获取文件列表"""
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
        
        # 按修改时间排序（最新的在前）
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return {
            "files": files,
            "count": len(files),
            "current_directory": current_dir
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/columns")
async def get_columns(file_path: str):
    """获取文件列信息"""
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
    """预览文件内容"""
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
        
        # 计算总行数
        total_rows = sum(1 for _ in open(file_path, 'r', encoding='utf-8', errors='ignore')) - 1
        
        return {
            "preview_data": preview_data,
            "preview_rows": len(preview_data),
            "total_rows": total_rows,
            "file_path": file_path
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate")
async def translate(request: dict):
    """翻译接口 - 连接到优化版NLLB服务"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        # 连接到优化版NLLB服务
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
    """批量翻译接口"""
    try:
        texts = request.get("texts", [])
        if not texts:
            return {"translated_texts": []}
        
        # 连接到优化版NLLB服务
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

def format_file_size(size):
    """格式化文件大小"""
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    else:
        return f"{size / (1024 * 1024):.1f} MB"

if __name__ == "__main__":
    print("启动NLLB翻译Web界面...")
    print("🌐 Web界面: http://localhost:3000")
    print("📡 翻译服务: http://localhost:8001")
    print("🔧 翻译优化: 本地字典 + 智能缓存 + 并发处理")
    uvicorn.run(app, host="0.0.0.0", port=3000, log_level="info")