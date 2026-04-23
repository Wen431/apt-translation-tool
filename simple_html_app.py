#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版HTML应用 - 解决Streamlit访问问题
使用Flask框架创建一个简单的CSV分析工具
"""

import os
import pandas as pd
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import json
from pathlib import Path

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = '.'
app.config['ALLOWED_EXTENSIONS'] = {'csv'}

# 全局变量存储数据
current_data = None
current_file = None

def allowed_file(filename):
    """检查文件扩展名"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def read_csv_with_encoding(filepath):
    """尝试不同编码读取CSV文件"""
    encodings = ['utf-8', 'gbk', 'latin1']
    
    for encoding in encodings:
        try:
            df = pd.read_csv(filepath, encoding=encoding)
            return df, encoding
        except UnicodeDecodeError:
            continue
    
    raise ValueError(f"无法读取文件 {filepath}，尝试了编码: {encodings}")

@app.route('/')
def index():
    """主页"""
    return '''
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🎯 新用户CSV分析工具</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            
            .header p {
                font-size: 1.2em;
                opacity: 0.9;
            }
            
            .content {
                padding: 30px;
            }
            
            .step {
                background: #f8f9fa;
                border-radius: 15px;
                padding: 25px;
                margin-bottom: 20px;
                border-left: 5px solid #667eea;
            }
            
            .step h3 {
                color: #333;
                margin-bottom: 15px;
                font-size: 1.4em;
            }
            
            .file-list {
                display: grid;
            }
            
            .file-item {
                background: white;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 15px;
                margin-bottom: 10px;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            
            .file-item:hover {
                border-color: #667eea;
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
            }
            
            .file-item.selected {
                border-color: #667eea;
                background: #f0f4ff;
            }
            
            .file-info {
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .file-name {
                font-weight: bold;
                color: #333;
            }
            
            .file-size {
                color: #666;
                font-size: 0.9em;
            }
            
            .load-button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 15px 30px;
                border-radius: 10px;
                font-size: 1.1em;
                cursor: pointer;
                transition: all 0.3s ease;
                width: 100%;
                margin-top: 20px;
            }
            
            .load-button:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
            }
            
            .load-button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
            
            .status {
                background: #e8f4fd;
                border: 1px solid #bee5eb;
                border-radius: 10px;
                padding: 15px;
                margin-top: 20px;
                display: none;
            }
            
            .status.success {
                background: #d4edda;
                border-color: #c3e6cb;
                display: block;
            }
            
            .status.error {
                background: #f8d7da;
                border-color: #f5c6cb;
                display: block;
            }
            
            .columns-selector {
                display: none;
                margin-top: 20px;
            }
            
            .column-checkbox {
                display: block;
                margin-bottom: 10px;
                padding: 10px;
                background: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                cursor: pointer;
            }
            
            .column-checkbox:hover {
                background: #f0f0f0;
            }
            
            .column-checkbox input {
                margin-right: 10px;
            }
            
            .preview-table {
                display: none;
                margin-top: 20px;
                overflow-x: auto;
            }
            
            .preview-table table {
                width: 100%;
                border-collapse: collapse;
                background: white;
                border-radius: 10px;
                overflow: hidden;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            
            .preview-table th {
                background: #667eea;
                color: white;
                padding: 12px;
                text-align: left;
            }
            
            .preview-table td {
                padding: 12px;
                border-bottom: 1px solid #eee;
            }
            
            .preview-table tr:hover {
                background: #f8f9fa;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎯 新用户CSV分析工具</h1>
                <p>简单三步，轻松分析您的数据</p>
            </div>
            
            <div class="content">
                <!-- 第一步：选择文件 -->
                <div class="step">
                    <h3>1. 📁 选择文件</h3>
                    <p>从列表中选择您要分析的CSV文件：</p>
                    <div class="file-list" id="fileList">
                        <!-- 文件列表将在这里动态生成 -->
                    </div>
                    <button class="load-button" id="loadButton" disabled onclick="loadSelectedFile()">
                        🚀 加载文件
                    </button>
                </div>
                
                <!-- 第二步：选择字段 -->
                <div class="step" id="step2" style="display: none;">
                    <h3>2. 📋 选择字段</h3>
                    <p>选择您要分析的字段：</p>
                    <div class="columns-selector" id="columnsSelector">
                        <!-- 字段选择器将在这里动态生成 -->
                    </div>
                    <button class="load-button" onclick="showPreview()">
                        📊 查看预览
                    </button>
                </div>
                
                <!-- 结果预览 -->
                <div class="step" id="step3" style="display: none;">
                    <h3>3. 📊 查看结果</h3>
                    <div class="preview-table" id="previewTable">
                        <!-- 数据预览将在这里显示 -->
                    </div>
                </div>
                
                <!-- 状态信息 -->
                <div class="status" id="statusMessage"></div>
            </div>
        </div>

        <script>
            let selectedFile = null;
            let fileData = null;
            let availableColumns = [];
            
            // 页面加载时获取文件列表
            document.addEventListener('DOMContentLoaded', function() {
                getFileList();
            });
            
            function getFileList() {
                fetch('/api/files')
                    .then(response => response.json())
                    .then(data => {
                        displayFileList(data.files);
                    })
                    .catch(error => {
                        showStatus('❌ 获取文件列表失败：' + error.message, 'error');
                    });
            }
            
            function displayFileList(files) {
                const fileList = document.getElementById('fileList');
                fileList.innerHTML = '';
                
                if (files.length === 0) {
                    fileList.innerHTML = '<p>📂 当前目录没有找到CSV文件</p>';
                    return;
                }
                
                files.forEach(file => {
                    const fileItem = document.createElement('div');
                    fileItem.className = 'file-item';
                    fileItem.onclick = () => selectFile(file, fileItem);
                    
                    fileItem.innerHTML = `
                        <div class="file-info">
                            <span class="file-name">${file.name}</span>
                            <span class="file-size">${formatFileSize(file.size)}</span>
                        </div>
                    `;
                    
                    fileList.appendChild(fileItem);
                });
            }
            
            function formatFileSize(bytes) {
                if (bytes === 0) return '0 Bytes';
                const k = 1024;
                const sizes = ['Bytes', 'KB', 'MB', 'GB'];
                const i = Math.floor(Math.log(bytes) / Math.log(k));
                return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
            }
            
            function selectFile(file, element) {
                // 移除之前的选择
                document.querySelectorAll('.file-item').forEach(item => {
                    item.classList.remove('selected');
                });
                
                // 选择当前文件
                element.classList.add('selected');
                selectedFile = file;
                
                // 启用加载按钮
                document.getElementById('loadButton').disabled = false;
            }
            
            function loadSelectedFile() {
                if (!selectedFile) {
                    showStatus('❌ 请先选择一个文件', 'error');
                    return;
                }
                
                showStatus('🔄 正在加载文件...', 'info');
                
                fetch(`/api/load/${selectedFile.name}`)
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            fileData = data.data;
                            availableColumns = data.columns;
                            showStatus(`✅ 文件加载成功！共 ${data.data.length} 行 × ${data.columns.length} 列`, 'success');
                            showStep2();
                        } else {
                            showStatus(`❌ 文件加载失败：${data.error}`, 'error');
                        }
                    })
                    .catch(error => {
                        showStatus('❌ 文件加载失败：' + error.message, 'error');
                    });
            }
            
            function showStep2() {
                document.getElementById('step2').style.display = 'block';
                
                const columnsSelector = document.getElementById('columnsSelector');
                columnsSelector.innerHTML = '';
                
                availableColumns.forEach(column => {
                    const checkbox = document.createElement('div');
                    checkbox.className = 'column-checkbox';
                    checkbox.innerHTML = `
                        <label>
                            <input type="checkbox" value="${column}" checked onchange="updatePreview()">
                            <strong>📊 ${column}</strong>
                        </label>
                    `;
                    columnsSelector.appendChild(checkbox);
                });
            }
            
            function showPreview() {
                const selectedColumns = Array.from(document.querySelectorAll('.column-checkbox input:checked'))
                    .map(input => input.value);
                
                if (selectedColumns.length === 0) {
                    showStatus('❌ 请至少选择一个字段', 'error');
                    return;
                }
                
                showStatus('🔄 正在生成预览...', 'info');
                
                // 显示预览表格
                const previewTable = document.getElementById('previewTable');
                previewTable.style.display = 'block';
                
                // 创建表格
                const table = document.createElement('table');
                
                // 表头
                const thead = document.createElement('thead');
                const headerRow = document.createElement('tr');
                selectedColumns.forEach(column => {
                    const th = document.createElement('th');
                    th.textContent = column;
                    headerRow.appendChild(th);
                });
                thead.appendChild(headerRow);
                table.appendChild(thead);
                
                // 表体（只显示前10行）
                const tbody = document.createElement('tbody');
                const previewData = fileData.slice(0, 10);
                previewData.forEach(row => {
                    const tr = document.createElement('tr');
                    selectedColumns.forEach(column => {
                        const td = document.createElement('td');
                        td.textContent = row[column] || '';
                        tr.appendChild(td);
                    });
                    tbody.appendChild(tr);
                });
                table.appendChild(tbody);
                
                previewTable.innerHTML = '';
                previewTable.appendChild(table);
                
                // 显示第三步
                document.getElementById('step3').style.display = 'block';
                
                showStatus(`✅ 预览生成成功！显示前10行数据`, 'success');
                
                // 滚动到预览
                previewTable.scrollIntoView({ behavior: 'smooth' });
            }
            
            function updatePreview() {
                // 如果预览已经显示，更新它
                if (document.getElementById('previewTable').style.display === 'block') {
                    showPreview();
                }
            }
            
            function showStatus(message, type) {
                const status = document.getElementById('statusMessage');
                status.textContent = message;
                status.className = `status ${type}`;
                status.style.display = 'block';
                
                // 3秒后自动隐藏成功消息
                if (type === 'success') {
                    setTimeout(() => {
                        status.style.display = 'none';
                    }, 3000);
                }
            }
        </script>
    </body>
    </html>
    '''

@app.route('/api/files')
def get_files():
    """获取CSV文件列表"""
    try:
        csv_files = []
        for file in os.listdir('.'):
            if file.endswith('.csv'):
                filepath = os.path.join('.', file)
                file_size = os.path.getsize(filepath)
                csv_files.append({
                    'name': file,
                    'size': file_size
                })
        
        return jsonify({'files': csv_files})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/load/<filename>')
def load_file(filename):
    """加载CSV文件"""
    global current_data, current_file
    
    try:
        if not allowed_file(filename):
            return jsonify({'success': False, 'error': '不支持的文件格式'})
        
        filepath = os.path.join('.', filename)
        df, encoding = read_csv_with_encoding(filepath)
        
        # 转换为字典格式
        data_dict = df.head(100).to_dict('records')  # 只取前100行用于预览
        
        current_data = df
        current_file = filename
        
        return jsonify({
            'success': True,
            'data': data_dict,
            'columns': df.columns.tolist(),
            'total_rows': len(df),
            'encoding': encoding
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # 检查是否有CSV文件
    csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
    if not csv_files:
        print("❌ 没有找到CSV文件，请确保当前目录有CSV文件")
    
    print(f"🚀 启动Flask服务器...")
    print(f"📁 当前目录: {os.getcwd()}")
    print(f"📄 CSV文件: {csv_files}")
    print(f"🌐 访问地址: http://localhost:8508")
    print(f"🌐 或 http://127.0.0.1:8508")
    
    app.run(host='127.0.0.1', port=8508, debug=True)