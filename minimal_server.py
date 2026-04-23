#!/usr/bin/env python3
# -*- coding: utf-8 """
"""
最小化服务器 - 只处理预览功能，不依赖翻译器
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
import re
import time
import glob
import pandas as pd

app = FastAPI(title="最小化预览服务器")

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

# API模型
class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

@app.get("/health")
async def health():
    return {
        "status": "ok", 
        "message": "最小化预览服务器", 
        "mode": "minimal",
        "purpose": "测试预览功能"
    }

@app.post("/translate/single")
async def translate_single(request: TranslationRequest):
    """单句翻译 - 返回示例"""
    return {
        "original": request.text,
        "translated": "示例翻译",
        "is_chinese": True,
        "quality_guaranteed": True,
        "message": "示例响应"
    }

@app.get("/api/columns")
def get_columns(file_path: str = ""):
    """获取CSV文件的列信息"""
    if not file_path:
        raise HTTPException(status_code=400, detail="文件路径不能为空")
    
    try:
        actual_path = file_path
        if not os.path.isabs(actual_path):
            actual_path = os.path.abspath(actual_path)
        
        if not os.path.exists(actual_path):
            raise HTTPException(status_code=404, detail=f"文件不存在: {actual_path}")
        
        df = pd.read_csv(actual_path)
        
        return {
            "file_path": actual_path,
            "columns": list(df.columns),
            "total_rows": len(df)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取列信息失败: {str(e)}")

@app.get("/api/preview")
def preview_file(file_path: str = "", preview_rows: int = 10, selected_columns: str = ""):
    """预览CSV文件"""
    if not file_path:
        raise HTTPException(status_code=400, detail="文件路径不能为空")
    
    try:
        actual_path = file_path
        if not os.path.isabs(actual_path):
            actual_path = os.path.abspath(actual_path)
        
        if not os.path.exists(actual_path):
            raise HTTPException(status_code=404, detail=f"文件不存在: {actual_path}")
        
        df = pd.read_csv(actual_path)
        
        if selected_columns:
            column_list = [col.strip() for col in selected_columns.split(',') if col.strip()]
            available_columns = [col for col in column_list if col in df.columns]
            if available_columns:
                df = df[available_columns]
        
        columns = list(df.columns)
        
        if preview_rows <= 0:
            return {
                "file_path": actual_path,
                "columns": columns,
                "total_rows": len(df)
            }
        
        rows = df.head(preview_rows).fillna('').astype(str).values.tolist()
        
        return {
            "file_path": actual_path,
            "all_columns": list(df.columns),
            "selected_columns": columns,
            "sample_data": rows,
            "total_rows": len(df),
            "preview_rows": len(rows)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预览文件失败: {str(e)}")

@app.get("/api/files")
def list_files(path: str = "."):
    """获取文件列表"""
    abs_path = os.path.abspath(path)
    
    try:
        csv_files = glob.glob(os.path.join(abs_path, "*.csv"))
        
        items = []
        for csv_file in csv_files:
            file_name = os.path.basename(csv_file)
            file_size = os.path.getsize(csv_file)
            
            items.append({
                "name": file_name,
                "path": csv_file,
                "size": file_size,
                "type": "csv"
            })
        
        return {
            "path": abs_path,
            "items": items,
            "total_count": len(items)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取文件列表失败: {str(e)}")

# Web界面路由
@app.get("/")
async def homepage():
    """主页"""
    return FileResponse("static/index.html")

if __name__ == "__main__":
    print("启动最小化预览服务器...")
    print("Web界面: http://localhost:8899")
    print("功能: 仅预览API，不依赖翻译器")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8899, log_level="info")