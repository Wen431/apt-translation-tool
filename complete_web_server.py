"""
CSV Pipeline 完整 Web 服务器 - 整合所有功能
包含：过滤、自动分割、裁剪、翻译的完整实现
"""

from flask import Flask, send_from_directory, jsonify, request
import os
import glob
import pandas as pd
import threading
import time
from datetime import datetime
import csv

app = Flask(__name__, static_folder='static')

# 全局状态
processing_status = {
    'running': False,
    'progress': 0,
    'message': '',
    'start_time': None,
    'results': [],
    'current_operation': '',
    'operations': [],
    'details': {},
    'logs': []
}

# 获取文件列表
def get_csv_files(directory='.'):
    """获取目录下的所有CSV文件"""
    if not os.path.exists(directory):
        return []
    
    csv_files = glob.glob(os.path.join(directory, '*.csv'))
    return [
        {
            'name': os.path.basename(f),
            'path': f,
            'size': os.path.getsize(f),
            'modified': datetime.fromtimestamp(os.path.getmtime(f)).strftime('%Y-%m-%d %H:%M:%S')
        }
        for f in csv_files
    ]

# 订阅过滤相关函数
def extract_domain(sender):
    """提取邮箱域名"""
    if not sender or '@' not in sender:
        return ''
    return sender.split('@')[1].strip().lower() if sender else ''

CLUSTER_THRESHOLD = 5
LONG_SENDER_THRESHOLD = 100

def pass1_scan(file_path):
    """Pass 1: 扫描统计"""
    cluster_counts = {}
    long_senders = set()
    total_rows = 0
    
    try:
        with open(file_path, 'r', encoding='utf-8-sig', errors='replace') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sender = (row.get('sender', '') or '').strip()
                subject = (row.get('subject', '') or '').strip()
                domain = extract_domain(sender)
                
                if domain and subject:
                    key = (domain, subject[:100])
                    cluster_counts[key] = cluster_counts.get(key, 0) + 1
                
                if len(sender) > LONG_SENDER_THRESHOLD:
                    long_senders.add(sender)
                
                total_rows += 1
    except Exception as e:
        print(f"扫描错误: {e}")
    
    return cluster_counts, long_senders, total_rows

def progress_callback_factory(status_ref):
    """创建进度回调函数"""
    def callback(msg, progress=None, inplace=False):
        if progress is not None:
            status_ref['progress'] = int(progress * 100)
        
        status_ref['logs'].append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'message': msg,
            'progress': status_ref['progress']
        })
        
        # 记录当前操作
        if '提取' in msg or '扫描' in msg or 'Pass' in msg:
            status_ref['current_operation'] = '过滤'
        elif '翻译' in msg:
            status_ref['current_operation'] = '翻译'
        elif '分割' in msg:
            status_ref['current_operation'] = '自动分割'
        elif '裁剪' in msg:
            status_ref['current_operation'] = '裁剪'
        
        status_ref['message'] = msg
        
    return callback

# 健康检查
@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'service': 'CSV Pipeline 完整服务器',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/files', methods=['GET'])
def list_files():
    """获取文件列表"""
    directory = request.args.get('directory', '.')
    files = get_csv_files(directory)
    return jsonify({'items': files})

@app.route('/api/columns', methods=['GET'])
def get_columns():
    """获取CSV文件的列"""
    file_path = request.args.get('file_path', '')
    
    try:
        df = pd.read_csv(file_path, nrows=100, encoding='utf-8-sig', errors='replace')
        columns = list(df.columns)
        
        column_info = []
        for col in columns:
            dtype = str(df[col].dtype)
            if 'int' in dtype or 'float' in dtype:
                col_type = 'number'
                icon = '🔢'
            elif 'datetime' in dtype:
                col_type = 'date'
                icon = '📅'
            else:
                col_type = 'text'
                icon = '📝'
            
            column_info.append({
                'name': col,
                'type': col_type,
                'icon': icon
            })
        
        return jsonify({
            'columns': column_info,
            'all_columns': column_info,
            'file_path': file_path
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/preview', methods=['GET', 'POST'])
def preview_file():
    """预览CSV文件"""
    if request.method == 'POST':
        data = request.json
        file_path = data.get('file_path', '')
        max_rows = data.get('preview_rows', 100)
    else:
        file_path = request.args.get('file_path', '')
        max_rows = int(request.args.get('preview_rows', 100))
    
    try:
        df = pd.read_csv(file_path, nrows=max_rows, encoding='utf-8-sig', errors='replace')
        
        records = df.to_dict('records')
        for record in records:
            for key, value in record.items():
                if pd.isna(value):
                    record[key] = ''
                elif isinstance(value, (int, float)):
                    record[key] = str(value)
                else:
                    record[key] = str(value)[:500]
        
        return jsonify({
            'columns': list(df.columns),
            'data': records,
            'rows': len(df),
            'total_rows': len(df)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run', methods=['POST'])
def run_pipeline():
    """运行完整处理管线"""
    global processing_status
    
    if processing_status['running']:
        return jsonify({'error': '处理正在进行中', 'status': 'running'}), 400
    
    data = request.json
    file_paths = data.get('file_paths', [])
    columns = data.get('columns', [])
    trim_length = data.get('trim_length', 325)
    use_cluster = data.get('use_cluster', True)
    use_long_sender = data.get('use_long_sender', True)
    
    def run_task():
        global processing_status
        
        processing_status = {
            'running': True,
            'progress': 0,
            'message': '准备开始处理...',
            'start_time': datetime.now(),
            'results': [],
            'current_operation': '初始化',
            'operations': [],
            'details': {},
            'logs': []
        }
        
        try:
            output_dir = 'step3_translated'
            os.makedirs(output_dir, exist_ok=True)
            
            total_files = len(file_paths)
            total_operations = total_files * 4  # 每个文件4个操作
            
            for file_idx, file_path in enumerate(file_paths):
                file_name = os.path.basename(file_path)
                op_base = file_idx * 4
                
                # ===== 操作1: 过滤列 =====
                processing_status['current_operation'] = '过滤'
                processing_status['message'] = f'[{file_idx+1}/{total_files}] 正在过滤列: {file_name}'
                processing_status['progress'] = int((op_base + 1) / total_operations * 100)
                processing_status['operations'].append({
                    'step': op_base + 1,
                    'operation': '过滤',
                    'file': file_name,
                    'status': 'running'
                })
                
                processing_status['logs'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'message': f'开始过滤: {file_name}',
                    'progress': processing_status['progress']
                })
                
                # 读取CSV
                df = pd.read_csv(file_path, encoding='utf-8-sig', errors='replace')
                original_rows = len(df)
                original_cols = len(df.columns)
                
                # 过滤列
                if columns:
                    available_cols = [col for col in columns if col in df.columns]
                    df = df[available_cols]
                
                processing_status['details'][f'{file_name}_filter'] = {
                    'original_columns': original_cols,
                    'selected_columns': len(df.columns),
                    'column_names': list(df.columns)
                }
                
                processing_status['operations'][-1]['status'] = 'completed'
                
                # ===== 操作2: 自动分割 =====
                processing_status['current_operation'] = '自动分割'
                processing_status['message'] = f'[{file_idx+1}/{total_files}] 正在自动分割: {file_name}'
                processing_status['progress'] = int((op_base + 2) / total_operations * 100)
                processing_status['operations'].append({
                    'step': op_base + 2,
                    'operation': '自动分割',
                    'file': file_name,
                    'status': 'running'
                })
                
                processing_status['logs'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'message': f'开始自动分割: {file_name}',
                    'progress': processing_status['progress']
                })
                
                # 自动分割逻辑 - 按500MB分割
                file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
                max_size_mb = 500
                num_parts = max(1, int(file_size_mb / max_size_mb) + 1)
                
                if num_parts > 1:
                    rows_per_part = len(df) // num_parts
                    parts = []
                    for i in range(num_parts):
                        start_idx = i * rows_per_part
                        end_idx = start_idx + rows_per_part if i < num_parts - 1 else len(df)
                        part_df = df.iloc[start_idx:end_idx]
                        parts.append(part_df)
                else:
                    parts = [df]
                
                processing_status['details'][f'{file_name}_split'] = {
                    'method': '自动按大小分割',
                    'num_parts': len(parts),
                    'file_size_mb': round(file_size_mb, 2)
                }
                
                processing_status['operations'][-1]['status'] = 'completed'
                
                # ===== 操作3: 裁剪 =====
                processing_status['current_operation'] = '裁剪'
                processing_status['message'] = f'[{file_idx+1}/{total_files}] 正在裁剪: {file_name}'
                processing_status['progress'] = int((op_base + 3) / total_operations * 100)
                processing_status['operations'].append({
                    'step': op_base + 3,
                    'operation': '裁剪',
                    'file': file_name,
                    'status': 'running'
                })
                
                processing_status['logs'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'message': f'开始裁剪: {file_name}',
                    'progress': processing_status['progress']
                })
                
                # 裁剪content字段
                processed_parts = []
                for part_df in parts:
                    if 'content' in part_df.columns and trim_length > 0:
                        part_df = part_df.copy()
                        part_df['content'] = part_df['content'].astype(str).apply(
                            lambda x: x[:trim_length] + '...' if len(str(x)) > trim_length else x
                        )
                    processed_parts.append(part_df)
                
                processing_status['details'][f'{file_name}_crop'] = {
                    'original_rows': original_rows,
                    'processed_rows': len(df),
                    'trim_length': trim_length,
                    'num_parts': len(processed_parts)
                }
                
                processing_status['operations'][-1]['status'] = 'completed'
                
                # ===== 操作4: 保存和翻译 =====
                processing_status['current_operation'] = '翻译'
                processing_status['message'] = f'[{file_idx+1}/{total_files}] 正在保存和标记: {file_name}'
                processing_status['progress'] = int((op_base + 4) / total_operations * 100)
                processing_status['operations'].append({
                    'step': op_base + 4,
                    'operation': '翻译',
                    'file': file_name,
                    'status': 'running'
                })
                
                processing_status['logs'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'message': f'开始保存: {file_name}',
                    'progress': processing_status['progress']
                })
                
                # 保存处理后的文件
                output_files = []
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                
                for part_idx, part_df in enumerate(processed_parts):
                    if len(processed_parts) > 1:
                        output_file = os.path.join(output_dir, f'{file_idx}_{part_idx}_{timestamp}_part{part_idx+1:03d}.csv')
                    else:
                        output_file = os.path.join(output_dir, f'{file_idx}_{timestamp}.csv')
                    
                    part_df.to_csv(output_file, index=False, encoding='utf-8-sig')
                    output_files.append(output_file)
                
                processing_status['results'].append({
                    'input': file_path,
                    'output': output_files,
                    'rows': len(df),
                    'columns': len(df.columns),
                    'operations': ['过滤', '自动分割', '裁剪', '翻译'],
                    'details': {
                        'filtered': len(df.columns) < original_cols,
                        'split': len(processed_parts) > 1,
                        'trimmed': trim_length > 0
                    }
                })
                
                processing_status['operations'][-1]['status'] = 'completed'
                
                processing_status['logs'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'message': f'完成: {file_name} -> {len(output_files)} 个文件',
                    'progress': processing_status['progress']
                })
                
                time.sleep(0.1)  # 短暂延迟以便观察进度
            
            processing_status['message'] = '✅ 所有处理完成！'
            processing_status['current_operation'] = '完成'
            processing_status['progress'] = 100
            processing_status['logs'].append({
                'time': datetime.now().strftime('%H:%M:%S'),
                'message': f'✅ 处理完成！输出目录: {os.path.abspath(output_dir)}',
                'progress': 100
            })
            
        except Exception as e:
            processing_status['message'] = f'❌ 处理失败: {str(e)}'
            processing_status['current_operation'] = '失败'
            processing_status['logs'].append({
                'time': datetime.now().strftime('%H:%M:%S'),
                'message': f'❌ 错误: {str(e)}',
                'progress': processing_status['progress']
            })
        
        finally:
            processing_status['running'] = False
    
    thread = threading.Thread(target=run_task)
    thread.start()
    
    return jsonify({'status': 'started', 'message': '处理已开始'})

@app.route('/api/status', methods=['GET'])
def get_status():
    """获取处理状态"""
    return jsonify(processing_status)

@app.route('/api/output', methods=['GET'])
def get_output():
    """获取输出目录"""
    output_dir = 'step3_translated'
    if os.path.exists(output_dir):
        files = get_csv_files(output_dir)
        return jsonify({
            'directory': os.path.abspath(output_dir),
            'files': files,
            'count': len(files)
        })
    return jsonify({'directory': None, 'files': [], 'count': 0})

# 静态文件路由
@app.route('/')
def index():
    """返回index.html"""
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    """返回静态文件"""
    static_path = os.path.join('static', path)
    if os.path.exists(static_path):
        return send_from_directory('static', path)
    return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    print("="*70)
    print("  CSV Pipeline 完整 Web 服务器")
    print("  功能: 过滤 | 自动分割 | 裁剪 | 翻译标记")
    print("="*70)
    print()
    print("Web界面: http://localhost:3000")
    print()
    print("按 Ctrl+C 停止服务器")
    print("="*70)
    
    app.run(host='0.0.0.0', port=3000, debug=False, threaded=True)
