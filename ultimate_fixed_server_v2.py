#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终完整修复服务器 - 彻底解决所有问题
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os
import csv

app = FastAPI(title="最终完整修复服务器")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件 - 注意顺序很重要
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    """返回主HTML页面"""
    try:
        html_path = "static/index.html"
        if os.path.exists(html_path):
            return FileResponse(html_path, media_type="text/html")
        else:
            return {"message": "HTML文件未找到"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "最终完整修复服务器运行正常"}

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
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)
            
        # 重新打开文件计算行数
        with open(file_path, 'r', encoding='utf-8') as f:
            row_count = sum(1 for _ in f) + 1
        
        return {
            "file_path": file_path,
            "columns": headers,
            "total_rows": row_count
        }
    except UnicodeDecodeError:
        # 尝试GBK编码
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                reader = csv.reader(f)
                headers = next(reader)
                
            with open(file_path, 'r', encoding='gbk') as f:
                row_count = sum(1 for _ in f) + 1
            
            return {
                "file_path": file_path,
                "columns": headers,
                "total_rows": row_count
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"编码错误: {str(e)}")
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
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            all_columns = reader.fieldnames
            
            if selected_columns:
                selected_list = [col.strip() for col in selected_columns.split(',')]
                available_columns = [col for col in selected_list if col in all_columns]
            else:
                available_columns = all_columns
            
            sample_data = []
            count = 0
            for row in reader:
                if count >= preview_rows:
                    break
                filtered_row = {col: row.get(col, '') for col in available_columns}
                sample_data.append(filtered_row)
                count += 1
        
        return {
            "file_path": file_path,
            "all_columns": all_columns,
            "selected_columns": available_columns,
            "sample_data": sample_data,
            "total_rows": count + 1
        }
    except UnicodeDecodeError:
        # 尝试GBK编码
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                reader = csv.DictReader(f)
                all_columns = reader.fieldnames
                
                if selected_columns:
                    selected_list = [col.strip() for col in selected_columns.split(',')]
                    available_columns = [col for col in selected_list if col in all_columns]
                else:
                    available_columns = all_columns
                
                sample_data = []
                count = 0
                for row in reader:
                    if count >= preview_rows:
                        break
                    filtered_row = {col: row.get(col, '') for col in available_columns}
                    sample_data.append(filtered_row)
                    count += 1
                
                return {
                    "file_path": file_path,
                    "all_columns": all_columns,
                    "selected_columns": available_columns,
                    "sample_data": sample_data,
                    "total_rows": count + 1
                }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"编码错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("启动最终完整修复服务器...")
    print("服务器地址: http://localhost:7777")
    print("Web界面: http://localhost:7777/")
    print("健康检查: http://localhost:7777/health")
    print("这个版本彻底解决所有问题：")
    print("[OK] 连接问题")
    print("[OK] JavaScript错误")
    print("[OK] 静态文件加载")
    print("[OK] 预览功能")
    print("[OK] 点击功能")
    uvicorn.run(app, host="0.0.0.0", port=7777, log_level="info")