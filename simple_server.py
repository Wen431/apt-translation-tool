#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版HTTP服务器 - 使用Python内置http.server
解决Streamlit访问问题的最终方案
"""

import os
import sys
import json
import pandas as pd
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse
import webbrowser

class CSVHTTPRequestHandler(SimpleHTTPRequestHandler):
    """自定义HTTP处理器，支持CSV文件分析"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory='.', **kwargs)
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/' or self.path == '/index.html':
            self.send_index_page()
        elif self.path.startswith('/api/files'):
            self.send_file_list()
        elif self.path.startswith('/api/load/'):
            self.load_csv_file()
        else:
            super().do_GET()
    
    def send_index_page(self):
        """发送主页面"""
        html_content = self.get_html_page()
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(html_content.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def send_file_list(self):
        """发送文件列表"""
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
            
            response = json.dumps({'files': csv_files}, ensure_ascii=False)
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(response.encode('utf-8'))))
            self.end_headers()
            self.wfile.write(response.encode('utf-8'))
        
        except Exception as e:
            error_response = json.dumps({'error': str(e)}, ensure_ascii=False)
            self.send_response(500)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(error_response.encode('utf-8'))))
            self.end_headers()
            self.wfile.write(error_response.encode('utf-8'))
    
    def load_csv_file(self):
        """加载CSV文件"""
        try:
            # 解析文件名
            parsed_path = urllib.parse.urlparse(self.path)
            filename = parsed_path.path.replace('/api/load/', '')
            
            if not filename.endswith('.csv'):
                response = json.dumps({'success': False, 'error': '不支持的文件格式'}, ensure_ascii=False)
                self.send_response(400)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(response.encode('utf-8'))))
                self.end_headers()
                self.wfile.write(response.encode('utf-8'))
                return
            
            filepath = os.path.join('.', filename)
            if not os.path.exists(filepath):
                response = json.dumps({'success': False, 'error': '文件不存在'}, ensure_ascii=False)
                self.send_response(404)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(response.encode('utf-8'))))
                self.end_headers()
                self.wfile.write(response.encode('utf-8'))
                return
            
            # 尝试不同编码读取CSV文件
            encodings = ['utf-8', 'gbk', 'latin1']
            df = None
            used_encoding = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(filepath, encoding=encoding)
                    used_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                response = json.dumps({'success': False, 'error': '无法读取文件，请检查编码格式'}, ensure_ascii=False)
                self.send_response(400)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(response.encode('utf-8'))))
                self.end_headers()
                self.wfile.write(response.encode('utf-8'))
                return
            
            # 转换为字典格式
            data_dict = df.head(100).to_dict('records')  # 只取前100行用于预览
            
            response = json.dumps({
                'success': True,
                'data': data_dict,
                'columns': df.columns.tolist(),
                'total_rows': len(df),
                'encoding': used_encoding,
                'file_info': {
                    'name': filename,
                    'size': os.path.getsize(filepath)
                }
            }, ensure_ascii=False)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(response.encode('utf-8'))))
            self.end_headers()
            self.wfile.write(response.encode('utf-8'))
        
        except Exception as e:
            error_response = json.dumps({'success': False, 'error': str(e)}, ensure_ascii=False)
            self.send_response(500)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(error_response.encode('utf-8'))))
            self.end_headers()
            self.wfile.write(error_response.encode('utf-8'))
    
    def get_html_page(self):
        """获取HTML页面内容"""
        return '''<!DOCTYPE html>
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
        
        .loading {
            text-align: center;
            padding: 20px;
            color: #667eea;
        }
        
        .loading::after {
            content: '';
            animation: dots 1.5s infinite;
        }
        
        @keyframes dots {
            0%, 20% { content: ''; }
            40% { content: '.'; }
            60% { content: '..'; }
            80%, 100% { content: '...'; }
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
                    <div class="loading">正在加载文件列表</div>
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
            
            fetch(`/api/load/${encodeURIComponent(selectedFile.name)}`)
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        fileData = data.data;
                        availableColumns = data.columns;
                        showStatus(`✅ 文件加载成功！共 ${data.total_rows} 行 × ${data.columns.length} 列 (编码: ${data.encoding})`, 'success');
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
            
            // 滚动到第二步
            document.getElementById('step2').scrollIntoView({ behavior: 'smooth' });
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
            
            showStatus(`✅ 预览生成成功！显示前10行数据，共 ${fileData.length} 行`, 'success');
            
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
</html>'''

def main():
    """主函数"""
    port = 8509
    
    # 检查是否有CSV文件
    csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
    if not csv_files:
        print("❌ 没有找到CSV文件，请确保当前目录有CSV文件")
        return
    
    print(f"🚀 启动简化HTTP服务器...")
    print(f"📁 当前目录: {os.getcwd()}")
    print(f"📄 CSV文件: {csv_files}")
    print(f"🌐 访问地址: http://localhost:{port}")
    print(f"🌐 或 http://127.0.0.1:{port}")
    print(f"⚡ 按 Ctrl+C 停止服务器")
    
    try:
        # 启动服务器
        server = HTTPServer(('127.0.0.1', port), CSVHTTPRequestHandler)
        print(f"✅ 服务器已启动，等待连接...")
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"🛑 服务器已停止")
        server.shutdown()

if __name__ == '__main__':
    main()