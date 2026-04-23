#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试服务器 - 包含所有API端点用于测试预览功能
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import pandas as pd

app = FastAPI(title="完整测试服务器")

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
    return {"message": "完整测试服务器运行正常"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "完整服务器运行正常"}

@app.get("/api/files")
async def get_files():
    """获取文件列表"""
    try:
        files = []
        for file in os.listdir('.'):
            if file.endswith('.csv'):
                files.append({
                    'name': file,
                    'path': file,
                    'size': os.path.getsize(file)
                })
        return {"items": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/columns")
async def get_columns(file_path: str = ""):
    """获取文件列信息"""
    if not file_path:
        raise HTTPException(status_code=400, detail="文件路径不能为空")
    
    try:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail=f"文件不存在: {file_path}")
        
        df = pd.read_csv(file_path)
        return {
            "file_path": file_path,
            "columns": list(df.columns),
            "total_rows": len(df)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/preview")
async def get_preview(file_path: str = "", preview_rows: int = 10, selected_columns: str = ""):
    """获取预览数据"""
    if not file_path:
        raise HTTPException(status_code=400, detail="文件路径不能为空")
    
    try:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail=f"文件不存在: {file_path}")
        
        df = pd.read_csv(file_path)
        
        # 处理选中的列
        if selected_columns:
            selected_list = [col.strip() for col in selected_columns.split(',')]
            available_columns = [col for col in selected_list if col in df.columns]
            preview_data = df[available_columns].head(preview_rows)
        else:
            preview_data = df.head(preview_rows)
        
        return {
            "file_path": file_path,
            "all_columns": list(df.columns),
            "selected_columns": list(preview_data.columns),
            "sample_data": preview_data.to_dict('records'),
            "total_rows": len(df)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("启动完整测试服务器...")
    uvicorn.run(app, host="0.0.0.0", port=8899, log_level="info")