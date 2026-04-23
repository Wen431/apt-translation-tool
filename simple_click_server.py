#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化点击功能测试服务器 - 专注于解决点击问题
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os

app = FastAPI(title="简化点击功能测试服务器")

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
    return {"status": "ok", "message": "简化点击功能测试服务器运行正常"}

if __name__ == "__main__":
    print("启动简化点击功能测试服务器...")
    print("服务器地址: http://localhost:9999")
    print("Web界面: http://localhost:9999/")
    print("健康检查: http://localhost:9999/health")
    print("专注解决点击功能问题！")
    uvicorn.run(app, host="0.0.0.0", port=9999, log_level="info")