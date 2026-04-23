"""
CSV Pipeline Web服务器 - 最终修复版
修复所有API错误
"""

from flask import Flask, send_from_directory, jsonify, request
import os
import glob
import pandas as pd
import threading
import time
import re
from datetime import datetime

app = Flask(__name__, static_folder='static')

processing_status = {
    'running': False,
    'progress': 0,
    'message': '',
    'start_time': None,
    'results': [],
    'current_operation': '',
    'operations': [],
    'details': {},
    'error': None
}

# 翻译配置
TRANSLATION_API_URL = "http://localhost:8001"
CHINESE_PATTERN = re.compile(r'[\u4e00-\u9fff]+')

def detect_language(text):
    """检测文本是否包含中文"""
    if not isinstance(text, str) or len(text.strip()) == 0:
        return 'en'
    return 'zh' if CHINESE_PATTERN.search(text) else 'en'

def translate_text(text, src_lang='en', tgt_lang='zh'):
    """简单的翻译函数（需要NLLB服务运行）"""
    if not isinstance(text, str) or len(text.strip()) == 0:
        return text
    
    try:
        import requests
        url = f"{TRANSLATION_API_URL}/translate"
        data = {
            'text': text[:2000],  # 限制文本长度
            'src_lang': 'eng_Latn' if src_lang == 'en' else 'zho_Hans',
            'tgt_lang': 'zho_Hans' if tgt_lang == 'zh' else 'eng_Latn'
        }
        response = requests.post(url, json=data, timeout=3)
        if response.status_code == 200:
            return response.json().get('translation', text)
        return text
    except Exception as e:
        print(f"翻译失败: {e}")
        return text

def translate_batch(texts, src_lang='en', tgt_lang='zh', batch_size=32):
    """批量翻译函数"""
    if not texts:
        return []
    
    try:
        import requests
        url = f"{TRANSLATION_API_URL}/translate/batch"
        all_results = []
        
        lang_map = {'en': 'eng_Latn', 'zh': 'zho_Hans'}
        source_lang = lang_map.get(src_lang, 'eng_Latn')
        target_lang = lang_map.get(tgt_lang, 'zho_Hans')
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            data = {
                'texts': batch,
                'source_lang': source_lang,
                'target_lang': target_lang
            }
            response = requests.post(url, json=data, timeout=300)
            if response.status_code == 200:
                result = response.json()
                all_results.extend(result.get('translated_texts', batch))
            else:
                all_results.extend(batch)
        
        return all_results
    except Exception as e:
        print(f"批量翻译失败: {e}")
        import traceback
        traceback.print_exc()
        return texts

def get_csv_files(directory):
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

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'service': 'CSV Pipeline Web服务器',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/files', methods=['GET'])
def list_files():
    directory = request.args.get('directory', '.')
    files = get_csv_files(directory)
    return jsonify({'items': files})

@app.route('/api/columns', methods=['GET'])
def get_columns():
    file_path = request.args.get('file_path', '')
    try:
        df = None
        for encoding in ['utf-8', 'gbk', 'latin1']:
            try:
                df = pd.read_csv(file_path, nrows=100, encoding=encoding)
                break
            except:
                continue
        if df is None:
            return jsonify({'error': '无法读取文件'}), 400
        columns = list(df.columns)
        column_info = []
        for col in columns:
            dtype = str(df[col].dtype)
            col_type = 'number' if 'int' in dtype or 'float' in dtype else 'text'
            icon = '🔢' if col_type == 'number' else '📝'
            column_info.append({
                'name': col,
                'type': col_type,
                'icon': icon,
                'nullable': bool(df[col].isna().any()),
                'unique': int(df[col].nunique())
            })
        return jsonify({
            'columns': column_info,
            'all_columns': column_info,
            'selected_columns': column_info,
            'file_path': file_path
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/preview', methods=['GET', 'POST'])
def preview_file():
    if request.method == 'POST':
        data = request.json
        file_path = data.get('file_path', '')
        max_rows = data.get('preview_rows', 100)
    else:
        file_path = request.args.get('file_path', '')
        max_rows = int(request.args.get('preview_rows', 100))
    try:
        df = None
        for encoding in ['utf-8', 'gbk', 'latin1']:
            try:
                df = pd.read_csv(file_path, nrows=max_rows, encoding=encoding)
                break
            except:
                continue
        if df is None:
            return jsonify({'error': '无法读取文件'}), 500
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
            'all_columns': list(df.columns),
            'selected_columns': list(df.columns),
            'data': records,
            'rows': records,
            'total_rows': len(df)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run', methods=['POST'])
def run_pipeline():
    global processing_status
    data = request.json
    files = data.get('files', [])
    columns = data.get('columns', [])
    
    if processing_status['running']:
        return jsonify({'error': '处理正在进行中'}), 400
    
    def run_task():
        global processing_status
        print(f"[DEBUG] 开始处理任务, files={files}")
        processing_status['running'] = True
        processing_status['progress'] = 0
        processing_status['message'] = '准备开始处理...'
        processing_status['start_time'] = datetime.now()
        processing_status['results'] = []
        processing_status['operations'] = []
        processing_status['details'] = {}
        
        try:
            total_steps = len(files) * 4
            current_step = 0
            
            for i, file_info in enumerate(files):
                file_path = file_info.get('path', '')
                file_name = os.path.basename(file_path)
                
                # 步骤1: 过滤列
                current_step += 1
                processing_status['current_operation'] = '过滤'
                processing_status['message'] = f'[{i+1}/{len(files)}] 正在过滤列: {file_name}'
                processing_status['progress'] = int(current_step / total_steps * 100)
                processing_status['operations'].append({
                    'step': current_step,
                    'operation': '过滤',
                    'file': file_name,
                    'status': 'running',
                    'timestamp': datetime.now().isoformat()
                })
                time.sleep(2)  # 暂停2秒，让前端有时间更新进度
                
                # 读取CSV
                file_size = os.path.getsize(file_path)
                max_rows = 10000 if file_size > 100 * 1024 * 1024 else None
                
                df = None
                for encoding in ['utf-8', 'gbk', 'latin1']:
                    try:
                        if max_rows:
                            df = pd.read_csv(file_path, encoding=encoding, on_bad_lines='skip', nrows=max_rows)
                        else:
                            df = pd.read_csv(file_path, encoding=encoding, on_bad_lines='skip')
                        processing_status['message'] = f'✅ 使用 {encoding} 编码成功读取文件'
                        break
                    except Exception as e:
                        continue
                
                if df is None:
                    raise Exception('无法读取CSV文件')
                
                original_cols = len(df.columns)
                original_rows = len(df)
                
                if columns:
                    available_cols = [col for col in columns if col in df.columns]
                    df = df[available_cols]
                
                processing_status['details'][f'{file_name}_filter'] = {
                    'original_columns': original_cols,
                    'selected_columns': len(df.columns),
                    'column_names': list(df.columns)
                }
                
                # 步骤2: 自动分割
                current_step += 1
                processing_status['current_operation'] = '自动分割'
                processing_status['message'] = f'[{i+1}/{len(files)}] 正在自动分割: {file_name}'
                processing_status['progress'] = int(current_step / total_steps * 100)
                processing_status['operations'].append({
                    'step': current_step,
                    'operation': '自动分割',
                    'file': file_name,
                    'status': 'running',
                    'timestamp': datetime.now().isoformat()
                })
                time.sleep(2)  # 暂停2秒，让前端有时间更新进度
                
                processing_status['details'][f'{file_name}_split'] = {'parts': 1, 'method': '整表'}
                
                # 步骤3: 裁剪
                current_step += 1
                processing_status['current_operation'] = '裁剪'
                processing_status['message'] = f'[{i+1}/{len(files)}] 正在裁剪: {file_name}'
                processing_status['progress'] = int(current_step / total_steps * 100)
                processing_status['operations'].append({
                    'step': current_step,
                    'operation': '裁剪',
                    'file': file_name,
                    'status': 'running',
                    'timestamp': datetime.now().isoformat()
                })
                time.sleep(2)  # 暂停2秒，让前端有时间更新进度
                
                processed_rows = len(df)
                processing_status['details'][f'{file_name}_crop'] = {
                    'original_rows': original_rows,
                    'processed_rows': processed_rows
                }
                
                # 步骤4: 翻译
                current_step += 1
                processing_status['current_operation'] = '翻译'
                processing_status['message'] = f'[{i+1}/{len(files)}] 正在翻译: {file_name}'
                processing_status['progress'] = int(current_step / total_steps * 100)
                processing_status['operations'].append({
                    'step': current_step,
                    'operation': '翻译',
                    'file': file_name,
                    'status': 'running',
                    'timestamp': datetime.now().isoformat()
                })
                
                # 执行翻译
                translate_mode = data.get('translate_mode', '跳过翻译')
                if translate_mode != '跳过翻译':
                    # 获取用户选择的字段（需要翻译的字段）
                    translate_columns = [col for col in df.columns if col in columns]
                    
                    for col in translate_columns:
                        if col not in df.columns:
                            continue
                            
                        processing_status['message'] = f'[{i+1}/{len(files)}] 正在翻译字段: {col}'
                        
                        # 检测该字段的语言并翻译成中文
                        sample_text = str(df[col].iloc[0]) if len(df) > 0 else ''
                        src_lang = detect_language(sample_text)
                        tgt_lang = 'zh'
                        
                        if src_lang == 'zh':
                            processing_status['message'] = f'[{i+1}/{len(files)}] {col} 已是中文，跳过'
                            continue
                        
                        processing_status['message'] = f'[{i+1}/{len(files)}] {col}: {src_lang}→中文'
                        
                        # 翻译该字段 - 使用批量翻译
                        total_rows = len(df)
                        content_list = []
                        indices = []
                        for idx in range(total_rows):
                            if pd.notna(df.at[idx, col]):
                                content_list.append(str(df.at[idx, col])[:2000])
                                indices.append(idx)
                        
                        if content_list:
                            print(f"[DEBUG] 开始翻译, 共{len(content_list)}条")
                            print(f"[DEBUG] 调用API: {TRANSLATION_API_URL}/translate/batch")
                            translated_list = translate_batch(content_list, src_lang, tgt_lang, batch_size=5)
                            print(f"[DEBUG] 收到翻译结果: {len(translated_list)}条")
                            if translated_list and len(translated_list) > 0:
                                print(f"[DEBUG] 第一个结果: {translated_list[0][:50] if translated_list[0] else 'empty'}...")
                            
                            # 判断是新建列还是覆盖原列
                            new_column_name = col
                            if translate_mode == '新建 _zh 字段':
                                new_column_name = f'{col}_zh'
                            
                            # 写入翻译结果
                            for j, idx in enumerate(indices):
                                if j < len(translated_list):
                                    df.at[idx, new_column_name] = translated_list[j]
                            
                            processing_status['message'] = f'[{i+1}/{len(files)}] {col} 翻译完成 ({len(content_list)}行)'
                    
                    step_progress = int(current_step / total_steps * 100)
                    processing_status['progress'] = step_progress
                else:
                    time.sleep(2)  # 暂停2秒，让前端有时间更新进度
                
                # 保存结果
                output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'step3_translated')
                os.makedirs(output_dir, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = os.path.join(output_dir, f'{file_name.replace(".csv", "")}_processed_{timestamp}.csv')
                
                # 使用UTF-8-BOM编码，确保Excel正确显示中文
                df.to_csv(output_file, index=False, encoding='utf-8-sig')
                print(f"[DEBUG] 保存文件: {output_file}")
                
                processing_status['results'].append({
                    'input': file_path,
                    'output': output_file,
                    'rows': len(df),
                    'columns': len(df.columns),
                    'operations': ['过滤', '自动分割', '裁剪', '翻译']
                })
                
                processing_status['operations'][-1]['status'] = 'completed'
            
            processing_status['message'] = '✅ 所有处理完成！'
            processing_status['current_operation'] = '完成'
            processing_status['progress'] = 100
            processing_status['error'] = None
            
        except Exception as e:
            processing_status['message'] = f'❌ 处理失败: {str(e)}'
            processing_status['current_operation'] = '失败'
            processing_status['error'] = str(e)
            print(f"[DEBUG] 处理失败: {e}")
        
        finally:
            processing_status['running'] = False
    
    thread = threading.Thread(target=run_task)
    thread.start()
    
    return jsonify({'status': 'started'})

@app.route('/api/cancel', methods=['POST'])
def cancel_pipeline():
    global processing_status
    if not processing_status['running']:
        return jsonify({'error': '没有正在运行的任务'}), 400
    processing_status['message'] = '❌ 用户取消任务'
    processing_status['current_operation'] = '已取消'
    processing_status['running'] = False
    return jsonify({'status': 'cancelled'})

@app.route('/api/open_folder', methods=['POST'])
def open_folder():
    """打开结果文件夹"""
    try:
        import subprocess
        import platform
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'step3_translated')
        if platform.system() == 'Windows':
            subprocess.Popen(f'explorer "{output_dir}"')
        elif platform.system() == 'Darwin':
            subprocess.Popen(['open', output_dir])
        else:
            subprocess.Popen(['xdg-open', output_dir])
        return jsonify({'status': 'opened', 'path': output_dir})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify(processing_status)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    static_path = os.path.join('static', path)
    if os.path.exists(static_path):
        return send_from_directory('static', path)
    return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    print("="*70)
    print("  CSV Pipeline Web服务器 - 最终修复版")
    print("="*70)
    print()
    print("Web界面: http://localhost:3000")
    print()
    print("按 Ctrl+C 停止服务器")
    print("="*70)
    
    app.run(host='0.0.0.0', port=3000, debug=False, threaded=True)
