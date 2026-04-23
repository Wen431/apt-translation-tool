#!/usr/bin/env python3
"""
本地NLLB翻译服务启动脚本
由于没有Docker环境，启动本地FastAPI服务
"""

import subprocess
import time
import os
import sys

def check_dependencies():
    """检查依赖是否安装"""
    print("🔍 检查依赖...")
    
    # 检查Python
    print(f"✅ Python版本: {sys.version}")
    
    # 检查pip
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ pip可用")
        else:
            print("❌ pip不可用")
            return False
    except:
        print("❌ pip不可用")
        return False
    
    return True

def install_requirements():
    """安装所需依赖"""
    print("\n📥 安装依赖...")
    
    requirements = [
        "fastapi",
        "uvicorn",
        "transformers",
        "torch",
        "tokenizers",
        "sentencepiece",
        "requests",
        "pydantic"
    ]
    
    for req in requirements:
        print(f"  安装 {req}...")
        try:
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", req
            ], capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                print(f"  ✅ {req} 安装成功")
            else:
                print(f"  ❌ {req} 安装失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"  ❌ {req} 安装异常: {e}")
            return False
    
    return True

def start_nllb_service():
    """启动NLLB服务"""
    print("\n🚀 启动NLLB服务...")
    
    # 创建服务脚本
    service_script = '''
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from typing import List, Dict

app = FastAPI(title="本地NLLB翻译服务")

class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

class BatchTranslationRequest(BaseModel):
    texts: List[str]
    source_lang: str = "eng_Latn"
    target_lang: str = "zho_Hans"

@app.get("/health")
async def health():
    return {"status": "ok", "message": "NLLB服务运行中"}

@app.post("/translate")
async def translate(request: TranslationRequest):
    """翻译单个文本"""
    # 这里先返回模拟翻译，实际需要集成真实模型
    return {
        "translated_text": f"[模拟翻译] {request.text}",
        "source_lang": request.source_lang,
        "target_lang": request.target_lang
    }

@app.post("/translate/batch")
async def translate_batch(request: BatchTranslationRequest):
    """批量翻译"""
    translations = []
    for text in request.texts:
        translations.append(f"[模拟翻译] {text}")
    
    return {
        "translations": translations,
        "batch_size": len(request.texts)
    }

@app.post("/translate/batch-mixed")
async def translate_batch_mixed(request: BatchTranslationRequest):
    """批量翻译（混合模式）"""
    return await translate_batch(request)

if __name__ == "__main__":
    print("🚀 启动本地NLLB服务...")
    print("🌐 服务地址: http://localhost:8001")
    print("📊 健康检查: http://localhost:8001/health")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
'''
    
    # 写入服务脚本
    with open("nllb_local_service.py", "w", encoding="utf-8") as f:
        f.write(service_script)
    
    print("✅ 服务脚本已创建")
    return "nllb_local_service.py"

def main():
    """主函数"""
    print("🚀 开始启动本地NLLB服务...")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        print("❌ 依赖检查失败，请先安装Python和pip")
        return
    
    # 安装依赖
    if not install_requirements():
        print("❌ 依赖安装失败")
        return
    
    # 启动服务
    service_file = start_nllb_service()
    
    print("\n🎉 准备启动服务！")
    print("⚠️  注意：这是一个模拟服务，会返回模拟翻译结果")
    print("💡 要获得真实翻译效果，需要集成真实的NLLB模型")
    
    # 等待用户确认
    input("\n按回车键启动服务，或Ctrl+C取消...")
    
    try:
        # 启动服务
        print(f"🚀 启动服务: {service_file}")
        subprocess.run([sys.executable, service_file])
    except KeyboardInterrupt:
        print("\n\n⏹️  服务已停止")
    except Exception as e:
        print(f"❌ 服务启动失败: {e}")

if __name__ == "__main__":
    main()
