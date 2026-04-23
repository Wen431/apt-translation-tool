#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os
import csv
import time

app = FastAPI(title="Complete API Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    html_path = "static/index.html"
    if os.path.exists(html_path):
        return FileResponse(html_path, media_type="text/html")
    return {"message": "HTML file not found"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "Server running"}

@app.get("/api/files")
async def get_files():
    try:
        files = []
        for file in os.listdir('.'):
            if file.endswith('.csv'):
                files.append({'name': file, 'path': file, 'size': os.path.getsize(file)})
        return {"items": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/columns")
async def get_columns(file_path: str = ""):
    if not file_path:
        raise HTTPException(status_code=400, detail="file_path required")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)
        with open(file_path, 'r', encoding='utf-8') as f:
            row_count = sum(1 for _ in f)
        return {"file_path": file_path, "columns": headers, "total_rows": row_count}
    except UnicodeDecodeError:
        with open(file_path, 'r', encoding='gbk') as f:
            reader = csv.reader(f)
            headers = next(reader)
        with open(file_path, 'r', encoding='gbk') as f:
            row_count = sum(1 for _ in f)
        return {"file_path": file_path, "columns": headers, "total_rows": row_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/preview")
async def get_preview(file_path: str = "", preview_rows: int = 10, selected_columns: str = ""):
    if not file_path:
        raise HTTPException(status_code=400, detail="file_path required")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            all_columns = reader.fieldnames
            if selected_columns:
                sel = [c.strip() for c in selected_columns.split(',')]
                avail = [c for c in sel if c in all_columns]
            else:
                avail = list(all_columns)
            data = []
            count = 0
            for row in reader:
                if count >= preview_rows:
                    break
                data.append({c: row.get(c, '') for c in avail})
                count += 1
        return {"file_path": file_path, "all_columns": all_columns, "selected_columns": avail, "sample_data": data, "total_rows": count}
    except UnicodeDecodeError:
        with open(file_path, 'r', encoding='gbk') as f:
            reader = csv.DictReader(f)
            all_columns = reader.fieldnames
            if selected_columns:
                sel = [c.strip() for c in selected_columns.split(',')]
                avail = [c for c in sel if c in all_columns]
            else:
                avail = list(all_columns)
            data = []
            count = 0
            for row in reader:
                if count >= preview_rows:
                    break
                data.append({c: row.get(c, '') for c in avail})
                count += 1
        return {"file_path": file_path, "all_columns": all_columns, "selected_columns": avail, "sample_data": data, "total_rows": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/run")
async def run_pipeline():
    return {"status": "success", "message": "Pipeline started", "timestamp": time.time()}

@app.get("/api/status")
async def get_status():
    return {"status": "idle", "message": "No task running", "progress": 0}

if __name__ == "__main__":
    print("Starting server on port 9000...")
    uvicorn.run(app, host="0.0.0.0", port=9001, log_level="info")