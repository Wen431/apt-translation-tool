#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试服务器 - 用于测试JavaScript修复
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="简单测试服务器")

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
    return {"message": "简单测试服务器运行正常"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "简单服务器运行正常"}

if __name__ == "__main__":
    print("启动简单测试服务器...")
    uvicorn.run(app, host="0.0.0.0", port=8899, log_level="info")