#!/usr/bin/env python3
# -*- coding: utf-8 """

from fastapi import FastAPI
import uvicorn

app = FastAPI(title="简单测试服务器")

@app.get("/health")
async def health():
    return {"status": "ok", "message": "简单服务器运行正常"}

@app.get("/api/test")
async def test():
    return {"status": "success", "message": "API测试正常"}

if __name__ == "__main__":
    print("启动简单测试服务器...")
    uvicorn.run(app, host="0.0.0.0", port=8899, log_level="info")