# NLLB 模型更换指南 - 600M版本

## 🎯 目标：达到40-50行/秒翻译速度

当前配置：facebook/nllb-200-3.3B (3.3B参数)
目标配置：facebook/nllb-200-distilled-600M (600M参数)

## 📋 前提条件检查

### 1. 检查当前运行的Docker容器
```bash
# 查看运行中的NLLB容器
docker ps | grep nllb

# 查看所有容器（包括已停止的）
docker ps -a | grep nllb
```

### 2. 找到当前容器的启动命令
```bash
# 获取容器的详细启动信息
docker inspect <容器ID或名称>

# 或者查看容器日志
docker logs <容器ID或名称>
```

## 🔧 方案1：直接Docker命令启动

### 停止并删除旧容器
```bash
# 停止容器
docker stop <容器ID或名称>

# 删除容器
docker rm <容器ID或名称>
```

### 启动新容器（600M模型）
```bash
docker run -d \
  --name nllb-600m \
  --gpus all \
  -p 8001:8001 \
  -e MODEL_NAME=facebook/nllb-200-distilled-600M \
  -e MAX_BATCH_SIZE=64 \
  -e MAX_WORKERS=4 \
  ghcr.io/huggingface/text-generation-inference:latest
```

**参数说明**：
- `--name nllb-600m`: 容器名称
- `--gpus all`: 使用所有GPU
- `-p 8001:8001`: 端口映射
- `MODEL_NAME=facebook/nllb-200-distilled-600M`: 关键参数，指定600M模型
- `MAX_BATCH_SIZE=64`: 批处理大小
- `MAX_WORKERS=4`: 并发工作进程数

## 🔧 方案2：使用Docker Compose

### 创建 docker-compose.yml
```yaml
version: '3.8'

services:
  nllb-600m:
    image: ghcr.io/huggingface/text-generation-inference:latest
    container_name: nllb-600m
    ports:
      - "8001:8001"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    environment:
      - MODEL_NAME=facebook/nllb-200-distilled-600M
      - MAX_BATCH_SIZE=64
      - MAX_WORKERS=4
      - MAX_TOTAL_TOKENS=2048
      - SHARDED=false
    restart: unless-stopped
```

### 启动服务
```bash
# 启动新配置
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 🔧 方案3：使用HuggingFace TGI（推荐）

Text Generation Inference (TGI) 是HuggingFace官方的高性能推理服务器。

### 1. 安装TGI
```bash
# 拉取TGI镜像
docker pull ghcr.io/huggingface/text-generation-inference:latest
```

### 2. 启动600M模型服务
```bash
docker run -d \
  --name nllb-600m-tgi \
  --gpus all \
  -p 8001:80 \
  -v /data/models:/data \
  ghcr.io/huggingface/text-generation-inference:latest \
  --model-id facebook/nllb-200-distilled-600M \
  --max-batch-size 64 \
  --max-total-tokens 2048 \
  --max-batch-total-tokens 8192
```

### 3. 测试服务
```bash
# 健康检查
curl http://localhost:8001/health

# 翻译测试
curl -X POST http://localhost:8001/generate \
  -H "Content-Type: application/json" \
  -d '{"inputs": "Hello, world!", "parameters": {"max_new_tokens": 100}}'
```

## 🔧 方案4：使用FastAPI自定义服务

如果您有自定义的NLLB FastAPI服务，修改模型加载代码：

### 1. 找到服务启动文件
```bash
# 查找Python服务文件
find . -name "*.py" | xargs grep -l "facebook/nllb"
find . -name "*.py" | xargs grep -l "AutoModelForSeq2SeqLM"
```

### 2. 修改模型加载代码
```python
# 原来的代码
model_name = "facebook/nllb-200-3.3B"

# 修改为
model_name = "facebook/nllb-200-distilled-600M"
```

### 3. 重启服务
```bash
# 停止旧服务
docker stop <容器ID>

# 使用新配置重启
docker-compose up -d
```

## 🧪 性能测试

### 1. 测试单个请求延迟
```bash
time curl -X POST http://localhost:8001/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, world!", "source_lang": "eng_Latn", "target_lang": "zho_Hans"}'
```

### 2. 测试批量处理
```bash
# 使用Python脚本测试
python translate_csv_hyper.py test.csv --batch 32 --workers 6
```

### 3. 监控GPU使用情况
```bash
# 在另一个终端运行
watch -n 1 nvidia-smi
```

## 📊 预期性能对比

| 指标 | 3.3B模型 | 600M模型 | 提升 |
|------|----------|----------|------|
| 模型大小 | 13GB | 2.4GB | 5.4倍减小 |
| 显存占用 | 6-8GB | 1-2GB | 4倍减小 |
| 单次推理 | 800ms | 150ms | 5.3倍提升 |
| 批处理速度 | 3行/s | 15-20行/s | 5-6倍 |
| 优化后速度 | - | **40-50行/s** | **13-17倍** |

## ⚠️ 常见问题

### 1. 端口冲突
```bash
# 检查端口占用
netstat -tuln | grep 8001

# 杀死占用端口的进程
kill -9 <PID>
```

### 2. GPU内存不足
```bash
# 减小batch size
docker run ... -e MAX_BATCH_SIZE=32 ...

# 或者减小模型精度
docker run ... -e QUANTIZE=bitsandbytes-nf4 ...
```

### 3. 模型下载慢
```bash
# 预下载模型
pip install huggingface_hub
huggingface-cli download facebook/nllb-200-distilled-600M --local-dir /data/models
```

## 🚀 启动后验证

### 1. 健康检查
```bash
curl http://localhost:8001/health
```

### 2. 简单翻译测试
```bash
curl -X POST http://localhost:8001/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, world!", "source_lang": "eng_Latn", "target_lang": "zho_Hans"}'
```

### 3. 运行完整测试
```bash
python translate_csv_hyper.py test.csv --batch 32 --workers 6
```

## 📝 Python脚本已优化

当前配置已针对600M模型优化：
- `DEFAULT_BATCH = 32` (适合600M模型)
- `DEFAULT_WORKERS = 6` (优化并发)
- 超级优化版本：[translate_csv_hyper.py](translate_csv_hyper.py)
- 内存优化版本：[translate_csv_memory_optimized.py](translate_csv_memory_optimized.py)

## 🎯 预期结果

完成以上步骤后，您的翻译速度应该能够达到：
- **基础速度**: 15-20行/秒
- **优化后**: 40-50行/秒
- **相对于3.3B模型**: 提升13-17倍
