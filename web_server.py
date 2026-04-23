import os
import sys
import glob
import locale
import threading
import queue
import time
import subprocess
from datetime import datetime
from typing import Optional, List, Dict
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import zipfile
from fastapi.responses import FileResponse, JSONResponse

# 设置编码为UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# 设置locale以正确处理文件名
try:
    locale.setlocale(locale.LC_ALL, 'zh_CN.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, '')
    except locale.Error:
        pass

# 导入现有的逻辑
from csv_pipeline import run_pipeline, ALL_COLUMNS, DEFAULT_COLUMNS

app = FastAPI(title="CSV Pipeline WebUI")

# 挂载静态文件（在API路由之前）
app.mount("/static", StaticFiles(directory="static", html=True), name="static")

# 允许跨域 (预防某些预览环境下的网络错误)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# 添加全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )

# 进度管理
class TaskStatus:
    def __init__(self):
        self.is_running = False
        self.progress_logs = []  # 格式: {"id": int, "time": str, "msg": str, "inplace": bool}
        self.progress = 0.0      # 0.0 到 1.0
        self.last_output_dir = None
        self.error = None
        self.start_time = 0
        self.end_time = 0
        self.log_counter = 0

status = TaskStatus()

def background_task(config):
    global status
    status.is_running = True
    status.start_time = time.time()
    status.progress_logs = []
    status.progress = 0.0
    status.log_counter = 0
    status.error = None
    
    def web_callback(msg, progress=None, inplace=False):
        timestamp = datetime.now().strftime("%H:%M:%S")
        clean_msg = msg.strip()
        if not clean_msg: return
        
        if progress is not None:
            status.progress = float(progress)
        
        status.log_counter += 1
        log_entry = {
            "id": status.log_counter,
            "time": timestamp,
            "msg": clean_msg,
            "inplace": inplace
        }

        if inplace and status.progress_logs:
            # 如果最后一条也是 inplace，则替换；否则追加
            if status.progress_logs[-1].get("inplace"):
                status.progress_logs[-1] = log_entry
            else:
                status.progress_logs.append(log_entry)
        else:
            status.progress_logs.append(log_entry)
        
        # 限制日志长度
        if len(status.progress_logs) > 1000:
            status.progress_logs.pop(0)

    try:
        output_dir = run_pipeline(config, progress_callback=web_callback)
        status.last_output_dir = output_dir
    except Exception as e:
        status.error = str(e)
        web_callback(f"ERROR: Task failed - {e}")
    finally:
        status.is_running = False
        status.end_time = time.time()

# --- API 接口 ---

class RunConfig(BaseModel):
    input_dir: str
    columns: List[str]
    trim_length: int
    translate_mode: str
    backend: Optional[str] = None
    use_cluster: bool = True
    use_long_sender: bool = True
    use_rules: bool = False
    do_split: bool = True
    file_paths: Optional[List[str]] = None

@app.get("/api/files")
def list_files(path: str = "."):
    # 直接扫描当前目录下的所有CSV文件
    abs_path = os.path.abspath(".")
    
    items = []
    
    try:
        # 获取当前目录下的所有CSV文件
        csv_files = glob.glob(os.path.join(abs_path, "*.csv"))
        
        for csv_file in csv_files:
            file_name = os.path.basename(csv_file)
            file_size = os.path.getsize(csv_file)
            
            # 处理文件名编码 - 使用sys.stdout.encoding
            try:
                # 尝试以UTF-8编码处理
                file_name_bytes = file_name.encode('utf-8', errors='ignore')
                file_name = file_name_bytes.decode('utf-8')
            except:
                # 如果UTF-8失败，尝试使用系统默认编码
                try:
                    file_name_bytes = file_name.encode(sys.stdout.encoding, errors='ignore')
                    file_name = file_name_bytes.decode('utf-8')
                except:
                    # 最后尝试，使用简单的清理
                    file_name = file_name.encode('ascii', errors='ignore').decode('ascii')
            
            items.append({
                "name": file_name,
                "path": csv_file.replace("\\", "/"),
                "type": "file",
                "size": f"{file_size / 1024 / 1024:.2f} MB"
            })
        
        
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    # 设置正确的响应头确保中文正确显示
    response = JSONResponse(content={"current_dir": abs_path, "items": items})
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    return response

import csv

@app.get("/api/columns")
def get_columns(file_path: str):
    """获取CSV文件的所有字段名"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path) or not abs_path.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid CSV file path")
    
    try:
        with open(abs_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            # 自动检测分隔符
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample else None
            
            reader = csv.reader(f, dialect=dialect) if dialect else csv.reader(f)
            header = next(reader, None)
            
            return {
                "columns": header or [],
                "file_path": file_path,
                "file_name": os.path.basename(file_path)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read CSV columns: {str(e)}")

import csv

@app.get("/api/preview")
def get_preview(file_path: str, selected_columns: str = "", preview_rows: int = 10):
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path) or not abs_path.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid CSV file path")
    
    try:
        # 获取文件大小
        file_size = os.path.getsize(abs_path)
        is_large_file = file_size > 100 * 1024 * 1024  # > 100MB
        
        # 对于大文件，限制预览行数
        actual_preview_rows = min(preview_rows, 100) if is_large_file else preview_rows
        
        columns = []
        rows = []
        
        with open(abs_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            # 自动检测分隔符
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample else None
            
            reader = csv.DictReader(f, dialect=dialect) if dialect else csv.DictReader(f)
            columns = reader.fieldnames or []
            
            # 处理选中的字段
            selected_list = []
            if selected_columns:
                selected_list = [col.strip() for col in selected_columns.split(',') if col.strip()]
            
            # 如果没有选择字段，默认选择所有字段
            if not selected_list:
                selected_list = columns
            else:
                # 确保选择的字段存在于CSV中
                selected_list = [col for col in selected_list if col in columns]
            
            # 对于大文件，只读取必要的行数
            count = 0
            for row in reader:
                if count >= actual_preview_rows:
                    break
                # 只保留选中的字段
                filtered_row = {col: row.get(col, '') for col in selected_list}
                rows.append(filtered_row)
                count += 1
                
        return {
            "filename": os.path.basename(abs_path),
            "all_columns": columns,
            "selected_columns": selected_list,
            "sample_data": rows,
            "total_rows": actual_preview_rows,
            "file_size": file_size,
            "file_size_mb": round(file_size / 1024 / 1024, 2),
            "file_size_gb": round(file_size / 1024 / 1024 / 1024, 2),
            "is_large_file": is_large_file,
            "actual_preview_rows": actual_preview_rows
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read CSV: {str(e)}")

@app.get("/api/scan_columns")
def scan_columns(file_path: str):
    """扫描CSV文件的所有字段"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path) or not abs_path.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid CSV file path")
    
    try:
        with open(abs_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            # 自动检测分隔符
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample else None
            
            reader = csv.DictReader(f, dialect=dialect) if dialect else csv.DictReader(f)
            columns = reader.fieldnames or []
            
        # 获取文件大小
        file_size = os.path.getsize(abs_path)
        
        return {
            "filename": os.path.basename(abs_path),
            "columns": columns,
            "column_count": len(columns),
            "file_size": file_size,
            "file_size_mb": round(file_size / 1024 / 1024, 2),
            "file_size_gb": round(file_size / 1024 / 1024 / 1024, 2),
            "is_large_file": file_size > 100 * 1024 * 1024  # > 100MB
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scan columns: {str(e)}")

@app.get("/api/file_info")
def get_file_info(file_path: str):
    """获取文件信息"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=400, detail="File not found")
    
    try:
        file_size = os.path.getsize(abs_path)
        file_stat = os.stat(abs_path)
        
        return {
            "filename": os.path.basename(abs_path),
            "file_size": file_size,
            "file_size_mb": round(file_size / 1024 / 1024, 2),
            "file_size_gb": round(file_size / 1024 / 1024 / 1024, 2),
            "is_large_file": file_size > 100 * 1024 * 1024,
            "last_modified": file_stat.st_mtime,
            "created": file_stat.st_ctime,
            "is_csv": abs_path.lower().endswith('.csv')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get file info: {str(e)}")

@app.get("/api/config_info")
def get_config_info():
    return {
        "all_columns": ALL_COLUMNS,
        "default_columns": DEFAULT_COLUMNS
    }

@app.post("/api/run")
def run_task(config: RunConfig, background_tasks: BackgroundTasks):
    if status.is_running:
        raise HTTPException(status_code=400, detail="Task already running")
    
    config_dict = config.model_dump()
    background_tasks.add_task(background_task, config_dict)
    return {"status": "success", "message": "Task started"}

@app.get("/api/status")
def get_status(after_id: int = 0):
    # 仅返回 ID 大于 after_id 的日志
    new_logs = [l for l in status.progress_logs if l["id"] > after_id]
    return {
        "is_running": status.is_running,
        "progress": status.progress,
        "logs": new_logs,
        "error": status.error,
        "output_dir": status.last_output_dir,
        "elapsed": time.time() - status.start_time if status.is_running else status.end_time - status.start_time
    }

@app.post("/api/open_folder")
def open_folder():
    if not status.last_output_dir or not os.path.exists(status.last_output_dir):
        raise HTTPException(status_code=400, detail="Output directory does not exist")
    
    path = os.path.abspath(status.last_output_dir)
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])
        return {"status": "success", "message": "Folder opened"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to open folder: {str(e)}")

@app.get("/api/final_result")
def get_final_result(file_path: str, selected_columns: str = ""):
    """获取最终处理结果"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path) or not abs_path.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid CSV file path")
    
    try:
        # 获取文件信息
        file_size = os.path.getsize(abs_path)
        is_large_file = file_size > 100 * 1024 * 1024
        
        # 读取CSV文件
        with open(abs_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            # 自动检测分隔符
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample else None
            
            reader = csv.DictReader(f, dialect=dialect) if dialect else csv.DictReader(f)
            columns = reader.fieldnames or []
            
            # 处理选中的字段
            selected_list = []
            if selected_columns:
                selected_list = [col.strip() for col in selected_columns.split(',') if col.strip()]
            
            # 如果没有选择字段，默认选择所有字段
            if not selected_list:
                selected_list = columns
            else:
                # 确保选择的字段存在于CSV中
                selected_list = [col for col in selected_list if col in columns]
            
            # 对于大文件，只读取前100行作为最终结果展示
            preview_rows = min(100, 1000) if is_large_file else 1000
            
            # 读取数据
            rows = []
            count = 0
            for row in reader:
                if count >= preview_rows:
                    break
                # 只保留选中的字段
                filtered_row = {col: row.get(col, '') for col in selected_list}
                rows.append(filtered_row)
                count += 1
                
        return {
            "filename": os.path.basename(abs_path),
            "all_columns": columns,
            "selected_columns": selected_list,
            "final_data": rows,
            "total_rows": count,
            "preview_rows": preview_rows,
            "file_size": file_size,
            "file_size_mb": round(file_size / 1024 / 1024, 2),
            "file_size_gb": round(file_size / 1024 / 1024 / 1024, 2),
            "is_large_file": is_large_file
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get final result: {str(e)}")

@app.get("/api/full_data")
def get_full_data(file_path: str, selected_columns: str = ""):
    """获取完整的CSV数据（仅限选中的字段）"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path) or not abs_path.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid CSV file path")
    
    try:
        # 获取文件信息
        file_size = os.path.getsize(abs_path)
        is_large_file = file_size > 100 * 1024 * 1024
        
        # 读取CSV文件
        with open(abs_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            # 自动检测分隔符
            sample = f.read(4096)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample else None
            
            reader = csv.DictReader(f, dialect=dialect) if dialect else csv.DictReader(f)
            columns = reader.fieldnames or []
            
            # 处理选中的字段
            selected_list = []
            if selected_columns:
                selected_list = [col.strip() for col in selected_columns.split(',') if col.strip()]
            
            # 如果没有选择字段，默认选择所有字段
            if not selected_list:
                selected_list = columns
            else:
                # 确保选择的字段存在于CSV中
                selected_list = [col for col in selected_list if col in columns]
            
            # 读取所有数据
            rows = []
            for row in reader:
                # 只保留选中的字段
                filtered_row = {col: row.get(col, '') for col in selected_list}
                rows.append(filtered_row)
                
        return {
            "filename": os.path.basename(abs_path),
            "all_columns": columns,
            "selected_columns": selected_list,
            "full_data": rows,
            "total_rows": len(rows),
            "file_size": file_size,
            "file_size_mb": round(file_size / 1024 / 1024, 2),
            "file_size_gb": round(file_size / 1024 / 1024 / 1024, 2),
            "is_large_file": is_large_file
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get full data: {str(e)}")

@app.get("/api/output_files")
def list_output_files():
    if not status.last_output_dir or not os.path.exists(status.last_output_dir):
        return {"files": []}
    
    files = []
    for f in os.listdir(status.last_output_dir):
        if f.lower().endswith(".csv"):
            files.append(f)
    return {"files": files}

@app.get("/api/download")
def download_result(filename: str):
    if not status.last_output_dir:
        raise HTTPException(status_code=400, detail="No output directory available")
    
    file_path = os.path.join(status.last_output_dir, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path, filename=filename)

@app.get("/api/download_all")
def download_all():
    if not status.last_output_dir or not os.path.exists(status.last_output_dir):
        raise HTTPException(status_code=400, detail="No output directory available")
    
    zip_filename = f"processed_{int(time.time())}.zip"
    zip_path = os.path.join(os.path.dirname(status.last_output_dir), zip_filename)
    
    try:
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for root, dirs, files in os.walk(status.last_output_dir):
                for file in files:
                    if file.lower().endswith('.csv'):
                        zipf.write(os.path.join(root, file), arcname=file)
        
        return FileResponse(zip_path, filename=zip_filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 根路径直接返回index.html
@app.get("/")
async def read_root():
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")

# 确保static目录存在
os.makedirs("static", exist_ok=True)

if __name__ == "__main__":
    port = 8899  # 修改为可用端口
    print(f"Starting WebUI at http://localhost:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
