// 版本号 - 用于缓存破坏
const SCRIPT_VERSION = '2.0.8';
console.log(`Script loaded, version: ${SCRIPT_VERSION}`);

// 全局变量
window.currentPreviewFilePath = null;
window._previewDebounceTimer = null;

// 格式化文件大小
window.formatFileSize = function(size) {
    if (size < 1024) {
        return size + ' B';
    } else if (size < 1024 * 1024) {
        return (size / 1024).toFixed(1) + ' KB';
    } else {
        return (size / (1024 * 1024)).toFixed(1) + ' MB';
    }
};

// 调试函数 - 验证API可用性
window.checkAPIAvailability = async function() {
    console.log('=== API可用性检查开始 ===');
    
    try {
        // 1. 检查服务器连接
        const healthResponse = await fetch('/health');
        console.log('健康检查:', healthResponse.status);
        if (!healthResponse.ok) {
            throw new Error(`服务器连接失败: ${healthResponse.status}`);
        }
        
        // 2. 检查列API
        const columnsResponse = await fetch('/api/columns?file_path=correct_big_test.csv');
        console.log('列API:', columnsResponse.status);
        if (!columnsResponse.ok) {
            throw new Error(`列API失败: ${columnsResponse.status}`);
        }
        
        // 3. 检查预览API
        const previewResponse = await fetch('/api/preview?file_path=correct_big_test.csv&preview_rows=1');
        console.log('预览API:', previewResponse.status);
        if (!previewResponse.ok) {
            throw new Error(`预览API失败: ${previewResponse.status}`);
        }
        
        console.log('=== 所有API正常 ===');
        alert('所有API检查通过！预览功能应该正常工作。');
        return true;
        
    } catch (error) {
        console.error('=== API检查失败 ===');
        console.error('错误:', error.message);
        alert(`API检查失败: ${error.message}\n请检查控制台获取详细信息。`);
        return false;
    }
};

// 日志管理
window.addOrUpdateLog = function(message, type = 'info', clickableUrl = null) {
    console.log(`[${type.toUpperCase()}] ${message}`);
    const logConsole = document.getElementById('log-console');
    if (!logConsole) return;
    const entry = document.createElement('div');
    const time = new Date().toLocaleTimeString();
    const colorMap = { info: '#2196F3', success: '#4CAF50', error: '#F44336', warning: '#FF9800' };
    entry.style.color = colorMap[type] || '#333';
    entry.style.padding = '4px 0';
    entry.style.borderBottom = '1px solid #eee';
    entry.style.fontSize = '13px';
    
    const timeSpan = document.createElement('span');
    timeSpan.textContent = `[${time}] `;
    timeSpan.style.color = '#666';
    entry.appendChild(timeSpan);
    
    if (clickableUrl && message.includes('📁 输出目录:')) {
        const textSpan = document.createElement('span');
        textSpan.textContent = message.substring(0, message.indexOf(':') + 1);
        textSpan.style.color = colorMap[type] || '#333';
        entry.appendChild(textSpan);
        
        const link = document.createElement('a');
        link.href = '#';
        link.textContent = message.substring(message.indexOf(':') + 2);
        link.style.color = '#2196F3';
        link.style.textDecoration = 'underline';
        link.style.cursor = 'pointer';
        link.onclick = (e) => {
            e.preventDefault();
            window.openResultFolder(clickableUrl);
        };
        entry.appendChild(link);
    } else {
        entry.textContent = `[${time}] ${message}`;
    }
    
    logConsole.appendChild(entry);
    logConsole.scrollTop = logConsole.scrollHeight;
};

// 选择文件处理
window.handleFileSelect = function() {
    const fileInput = document.getElementById('file-input');
    const selectedFiles = document.getElementById('selected-files');
    const processBtn = document.getElementById('process-btn');
    
    if (fileInput.files.length > 0) {
        const fileName = fileInput.files[0].name;
        selectedFiles.textContent = fileName;
        processBtn.disabled = false;
        
        // 添加到文件列表
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <div class="file-info">
                <input type="checkbox" class="file-checkbox" data-file="${fileName}" onchange="updateSelectedFiles()">
                <span class="file-name">${fileName}</span>
            </div>
            <div class="file-actions">
                <button onclick="window.previewFile('${fileName}')" class="btn-preview">预览</button>
                
                <button onclick="window.removeFile('${fileName}')" class="btn-remove">移除</button>
            </div>
        `;
        
        const fileList = document.getElementById('file-list');
        if (fileList) {
            fileList.appendChild(fileItem);
        }
        
        window.addOrUpdateLog(`✅ 已选择文件: ${fileName}`, 'success');
    } else {
        selectedFiles.textContent = '未选择文件';
        processBtn.disabled = true;
    }
};

// 移除文件
window.removeFile = function(fileName) {
    const fileItems = document.querySelectorAll('.file-item');
    fileItems.forEach(item => {
        if (item.querySelector('.file-name').textContent === fileName) {
            item.remove();
        }
    });
    
    window.addOrUpdateLog(`❌ 已移除文件: ${fileName}`, 'info');
};

// 处理进度更新
window.updateProgress = function(percent, message) {
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    
    if (progressFill) progressFill.style.width = `${percent}%`;
    if (progressText) progressText.textContent = message;
    
    window.addOrUpdateLog(`📊 进度: ${percent}% - ${message}`, 'info');
};

window.previewFile = async function(file_path) {
    console.log('开始预览文件:', file_path);
    
    if (!file_path) {
        window.addOrUpdateLog('❌ 请选择文件', 'error');
        return;
    }
    
    window.currentPreviewFilePath = file_path;
    
    const previewModal = document.getElementById('preview-modal');
    if (!previewModal) {
        window.addOrUpdateLog('❌ 找不到预览弹窗容器', 'error');
        return;
    }
    
    const progressContainer = document.getElementById('preview-progress');
    const progressText = document.getElementById('preview-progress-text');
    const progressFill = document.getElementById('preview-progress-fill');
    
    if (!progressContainer || !progressText || !progressFill) {
        window.addOrUpdateLog('❌ 找不到进度条元素', 'error');
        return;
    }
    
    previewModal.classList.add('hidden');
    previewModal.classList.remove('active');
    
    try {
        progressContainer.style.display = 'block';
        progressText.textContent = '正在获取文件信息...';
        progressFill.style.width = '0%';
        
        // 使用web_server_3000.py的API端点
        let columnsRes = await fetch(`/api/columns?file_path=${encodeURIComponent(file_path)}`);
        if (!columnsRes.ok) throw new Error(`API请求失败: ${columnsRes.status} ${columnsRes.statusText}`);
        let columnsData = await columnsRes.json();
        
        console.log('获取到列信息:', columnsData);
        
        // web_server_3000.py返回的格式: {columns: [{name, type, icon, ...}, ...]}
        const columnArray = columnsData.columns || columnsData.all_columns || columnsData.selected_columns || [];
        
        if (!Array.isArray(columnArray) || columnArray.length === 0) {
            throw new Error('列数据无效或为空: ' + JSON.stringify(columnsData));
        }
        
        // 从column对象中提取列名
        const columnList = columnArray.map(col => typeof col === 'string' ? col : col.name);
        console.log('提取的列名:', columnList);
        
        window.renderFieldCheckboxes(columnList);
        progressText.textContent = '字段扫描完成';
        progressFill.style.width = '25%';
        
        await new Promise(resolve => setTimeout(resolve, 300));
        
        const previewRowsEl = document.getElementById('preview-rows');
        const rowLimit = previewRowsEl ? parseInt(previewRowsEl.value) : 10;
        let selectedColumns = window.fetchFieldSelection(file_path);
        
        if (selectedColumns.length === 0) {
            selectedColumns = [...columnList];
            console.log('默认选择所有字段:', selectedColumns);
        }
        
        progressText.textContent = '正在加载预览数据...';
        progressFill.style.width = '50%';
        
        console.log('开始请求预览数据，选中的字段:', selectedColumns);
        
        // 使用web_server_3000.py的API端点
        const previewUrl = `/api/preview?file_path=${encodeURIComponent(file_path)}&preview_rows=${rowLimit}`;
        console.log('请求URL:', previewUrl);
        
        let previewRes = await fetch(previewUrl);
        if (!previewRes.ok) throw new Error(`预览数据请求失败: ${previewRes.status} ${previewRes.statusText}`);
        let previewData = await previewRes.json();
        
        console.log('收到预览数据响应:', previewData);
        console.log('previewData.keys():', Object.keys(previewData));
        
        // web_server_3000.py返回格式: {columns: [...], data/rows/sample_data: [{}, {}, ...]}
        const columns = previewData.columns || previewData.all_columns || [];
        const rows = previewData.data || previewData.rows || previewData.sample_data || [];
        
        console.log('提取的columns:', columns);
        console.log('columns类型:', typeof columns);
        console.log('columns是否为数组:', Array.isArray(columns));
        if (columns && columns.length > 0) {
            console.log('columns[0]:', columns[0], '类型:', typeof columns[0]);
        }
        
        console.log('提取的rows:', rows);
        console.log('rows类型:', typeof rows);
        console.log('rows是否为数组:', Array.isArray(rows));
        if (rows && rows.length > 0) {
            console.log('rows[0]:', rows[0]);
            console.log('rows[0]类型:', typeof rows[0]);
            console.log('rows[0]是否为数组:', Array.isArray(rows[0]));
        }
        
        console.log('处理后的数据 - 列数:', columns.length, '行数:', rows.length);
        
        if (columns.length > 0 && rows.length > 0) {
            const table = document.getElementById('preview-table');
            if (!table) throw new Error('找不到预览表格元素');
            
            window.renderPreviewTable(columns, rows);
            progressText.textContent = `✅ 预览完成 (${rows.length} 行数据)`;
            progressFill.style.width = '100%';
            
            setTimeout(() => {
                progressContainer.style.display = 'none';
                progressFill.style.width = '0%';
            }, 1000);
            
            previewModal.classList.remove('hidden');
            previewModal.classList.add('active');
            window.addOrUpdateLog(`✅ 预览完成: ${columns.length} 列, ${rows.length} 行`, 'success');
        } else {
            throw new Error('预览数据为空或格式错误');
        }
    } catch (err) {
        console.error('预览异常:', err);
        window.addOrUpdateLog(`❌ 预览失败: ${err.message}`, 'error');
        progressText.textContent = `❌ ${err.message}`;
    }
};

// 渲染字段复选框
window.renderFieldCheckboxes = function(columns) {
    console.log('渲染字段复选框:', columns);
    const container = document.getElementById('field-checkboxes');
    if (!container) {
        console.error('找不到字段复选框容器');
        return;
    }
    
    const prevChecked = Array.from(container.querySelectorAll('input[type="checkbox"]'))
        .filter(cb => cb.checked)
        .map(cb => cb.value);
    
    container.innerHTML = '';
    columns.forEach(column => {
        const div = document.createElement('div');
        div.className = 'checkbox-item';
        const isChecked = prevChecked.length > 0 ? prevChecked.includes(column) : true;
        div.innerHTML = `
            <input type="checkbox" id="field-${column}" value="${column}" ${isChecked ? 'checked' : ''}>
            <label for="field-${column}">${column}</label>
        `;
        container.appendChild(div);
    });
    
    updateSelectedCount();
    
    // 添加选择变化监听
    container.addEventListener('change', function() {
        updateSelectedCount();
        if (window.currentPreviewFilePath) {
            if (window._previewDebounceTimer) clearTimeout(window._previewDebounceTimer);
            window._previewDebounceTimer = setTimeout(() => {
                window.previewFile(window.currentPreviewFilePath);
            }, 500);
        }
    });

    const pipelineContainer = document.getElementById('column-checkboxes');
    if (pipelineContainer) {
        pipelineContainer.innerHTML = '';
        columns.forEach(column => {
            const label = document.createElement('label');
            label.style.cssText = 'display:flex;align-items:center;gap:6px;padding:4px 0;';
            label.innerHTML = `<input type="checkbox" value="${column}" checked> ${column}`;
            pipelineContainer.appendChild(label);
        });
        pipelineContainer.onchange = function() {
            window.updatePipelineFieldsCount();
        };
        window.updatePipelineFieldsCount();
    }
};

// 更新选中字段计数
window.updateSelectedCount = function() {
    const checkboxes = document.querySelectorAll('#field-checkboxes input[type="checkbox"]:checked');
    const count = checkboxes.length;
    const total = document.querySelectorAll('#field-checkboxes input[type="checkbox"]').length;
    const selectedCount = document.getElementById('field-selected-count');
    
    if (selectedCount) {
        selectedCount.textContent = `已选择 ${count} 个字段（共 ${total} 个）`;
    }
};

window.updatePipelineFieldsCount = function() {
    const checkboxes = document.querySelectorAll('#column-checkboxes input[type="checkbox"]:checked');
    const total = document.querySelectorAll('#column-checkboxes input[type="checkbox"]').length;
    const el = document.getElementById('selected-fields-count');
    if (el) {
        el.textContent = `已选 ${checkboxes.length} 个字段（共 ${total} 个）`;
    }
};

window.selectAllPipelineFields = function() {
    document.querySelectorAll('#column-checkboxes input[type="checkbox"]').forEach(cb => cb.checked = true);
    window.updatePipelineFieldsCount();
};

window.deselectAllPipelineFields = function() {
    document.querySelectorAll('#column-checkboxes input[type="checkbox"]').forEach(cb => cb.checked = false);
    window.updatePipelineFieldsCount();
};

// 全选字段
window.selectAllFields = function() {
    const checkboxes = document.querySelectorAll('#field-checkboxes input[type="checkbox"]');
    checkboxes.forEach(cb => cb.checked = true);
    updateSelectedCount();
};

window.deselectAllFields = function() {
    const checkboxes = document.querySelectorAll('#field-checkboxes input[type="checkbox"]');
    checkboxes.forEach(cb => cb.checked = false);
    updateSelectedCount();
};

// 获取字段选择状态
window.fetchFieldSelection = function(file_path) {
    console.log('获取字段选择状态:', file_path);
    
    try {
        const checkboxes = document.querySelectorAll('#field-checkboxes input[type="checkbox"]');
        if (checkboxes.length > 0) {
            const selectedColumns = Array.from(checkboxes)
                .filter(cb => cb.checked)
                .map(cb => cb.value);
            console.log('当前选中的字段:', selectedColumns);
            return selectedColumns;
        }
    } catch (error) {
        console.error('获取字段选择状态失败:', error);
    }
    
    return [];
};

// 全选/取消全选CSV文件
window.toggleSelectAll = function() {
    const selectAllCheckbox = document.getElementById('select-all');
    const fileCheckboxes = document.querySelectorAll('.file-checkbox');
    
    if (selectAllCheckbox) {
        const isChecked = selectAllCheckbox.checked;
        fileCheckboxes.forEach(checkbox => {
            checkbox.checked = isChecked;
            
            // 更新选中状态的视觉效果
            const fileItem = checkbox.closest('.file-item');
            if (fileItem) {
                if (isChecked) {
                    fileItem.classList.add('selected');
                } else {
                    fileItem.classList.remove('selected');
                }
            }
        });
        
        // 更新选中文件统计
        window.updateSelectedFiles();
        
        const action = isChecked ? '全选' : '取消全选';
        window.addOrUpdateLog(`📁 ${action}所有CSV文件，共 ${fileCheckboxes.length} 个文件`, 'info');
    }
};

// 清除所有选择
window.clearSelection = function() {
    const fileCheckboxes = document.querySelectorAll('.file-checkbox');
    const selectAllCheckbox = document.getElementById('select-all');
    
    fileCheckboxes.forEach(checkbox => {
        checkbox.checked = false;
        
        // 更新选中状态的视觉效果
        const fileItem = checkbox.closest('.file-item');
        if (fileItem) {
            fileItem.classList.remove('selected');
        }
    });
    
    // 更新全选复选框状态
    if (selectAllCheckbox) {
        selectAllCheckbox.checked = false;
        selectAllCheckbox.indeterminate = false;
    }
    
    // 更新选中文件统计
    window.updateSelectedFiles();
    
    window.addOrUpdateLog('🧹 已清除所有选择', 'info');
};

// 更新选中文件
window.updateSelectedFiles = function() {
    const checkboxes = document.querySelectorAll('.file-checkbox');
    const selectedFiles = Array.from(checkboxes)
        .filter(cb => cb.checked)
        .map(cb => cb.dataset.file);
    
    const selectedCount = selectedFiles.length;
    const totalSize = Array.from(checkboxes)
        .filter(cb => cb.checked)
        .reduce((total, cb) => {
            const fileItem = cb.closest('.file-item');
            const sizeText = fileItem.querySelector('.file-size')?.textContent || '0 MB';
            const size = parseFloat(sizeText) || 0;
            return total + size;
        }, 0);
    
    document.getElementById('selected-count').textContent = `已选择 ${selectedCount} 个文件`;
    document.getElementById('selected-size').textContent = `总大小 ${totalSize.toFixed(1)} MB`;
    
    // 更新全选复选框状态
    const selectAllCheckbox = document.getElementById('select-all');
    if (selectAllCheckbox) {
        const totalCheckboxes = checkboxes.length;
        const allChecked = selectedCount === totalCheckboxes && totalCheckboxes > 0;
        const someChecked = selectedCount > 0;
        
        selectAllCheckbox.checked = allChecked;
        selectAllCheckbox.indeterminate = someChecked && !allChecked;
    }
    
    console.log('选中的文件:', selectedFiles);
    return selectedFiles;
};

// 更新选中字段
window.updateSelectedFields = function() {
    const checkboxes = document.querySelectorAll('#field-checkboxes input[type="checkbox"]');
    const selectedColumns = Array.from(checkboxes)
        .filter(cb => cb.checked)
        .map(cb => cb.value);
    
    console.log('更新选中字段:', selectedColumns);
    
    // 重新渲染预览
    if (window.currentPreviewFilePath) {
        window.previewFile(window.currentPreviewFilePath);
    }
};

// 刷新预览
window.refreshPreview = function() {
    console.log('刷新预览');
    if (window.currentPreviewFilePath) {
        window.previewFile(window.currentPreviewFilePath);
    }
};

// 渲染预览表格
window.renderPreviewTable = function(columns, rows) {
    console.log('渲染预览表格:', columns.length, '列', rows.length, '行');
    
    const table = document.getElementById('preview-table');
    if (!table) {
        console.error('找不到预览表格');
        return;
    }
    
    // 检查数据格式：对象数组还是嵌套数组
    const isArrayFormat = Array.isArray(rows[0]);
    
    if (isArrayFormat) {
        console.log('检测到数组格式数据');
    } else {
        console.log('检测到对象格式数据');
    }
    
    // 生成表头
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    columns.forEach(column => {
        const th = document.createElement('th');
        th.textContent = column;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);
    
    // 生成表体
    const tbody = document.createElement('tbody');
    rows.forEach((row, index) => {
        const tr = document.createElement('tr');
        
        if (isArrayFormat) {
            // 处理嵌套数组格式
            columns.forEach((column, colIndex) => {
                const td = document.createElement('td');
                let rawValue = row[colIndex];
                
                // 统一转换为字符串处理
                let value = '';
                if (rawValue === null || rawValue === undefined || rawValue === '') {
                    value = '';
                } else if (Array.isArray(rawValue) || (typeof rawValue === 'object' && rawValue !== null)) {
                    // 如果是数组或对象，尝试JSON序列化或转为字符串
                    value = typeof rawValue.toString === 'function' && rawValue.toString() !== '[object Object]' 
                        ? rawValue.toString() 
                        : JSON.stringify(rawValue);
                } else {
                    value = String(rawValue);
                }
                
                // 处理显示
                if (value === '') {
                    td.textContent = '';
                    td.className = 'empty-cell';
                } else if (!isNaN(rawValue) && typeof rawValue !== 'boolean') {
                    // 尝试解析为数字
                    const num = Number(rawValue);
                    if (!isNaN(num)) {
                        td.textContent = num.toLocaleString();
                        td.className = 'numeric-cell';
                    } else {
                        const text = value.length > 100 ? value.substring(0, 100) + '...' : value;
                        td.textContent = text;
                        if (value.length > 100) td.title = value;
                    }
                } else {
                    const text = value.length > 100 ? value.substring(0, 100) + '...' : value;
                    td.textContent = text;
                    if (value.length > 100) td.title = value;
                }
                
                tr.appendChild(td);
            });
        } else {
            // 处理对象格式
            columns.forEach(column => {
                const td = document.createElement('td');
                let rawValue = row[column];
                
                // 统一转换为字符串处理
                let value = '';
                if (rawValue === null || rawValue === undefined || rawValue === '') {
                    value = '';
                } else if (Array.isArray(rawValue) || (typeof rawValue === 'object' && rawValue !== null)) {
                    value = typeof rawValue.toString === 'function' && rawValue.toString() !== '[object Object]' 
                        ? rawValue.toString() 
                        : JSON.stringify(rawValue);
                } else {
                    value = String(rawValue);
                }
                
                // 处理显示
                if (value === '') {
                    td.textContent = '';
                    td.className = 'empty-cell';
                } else if (!isNaN(rawValue) && typeof rawValue !== 'boolean') {
                    const num = Number(rawValue);
                    if (!isNaN(num)) {
                        td.textContent = num.toLocaleString();
                        td.className = 'numeric-cell';
                    } else {
                        const text = value.length > 100 ? value.substring(0, 100) + '...' : value;
                        td.textContent = text;
                        if (value.length > 100) td.title = value;
                    }
                } else {
                    const text = value.length > 100 ? value.substring(0, 100) + '...' : value;
                    td.textContent = text;
                    if (value.length > 100) td.title = value;
                }
                
                tr.appendChild(td);
            });
        }
        
        tbody.appendChild(tr);
    });
    
    // 清空表格并重新填充
    table.innerHTML = '';
    table.appendChild(thead);
    table.appendChild(tbody);
    
    console.log('表格渲染完成');
    
    // 添加表格滚动功能
    const container = document.querySelector('.preview-table-container');
    if (container) {
        container.scrollTop = 0;
    }
};

// 关闭预览弹窗
window.closePreviewModal = function() {
    const modal = document.getElementById('preview-modal');
    if (modal) {
        modal.classList.add('hidden');
        modal.classList.remove('active');
        window.addOrUpdateLog('📋 预览弹窗已关闭', 'info');
    }
};

// 隐藏预览弹窗（别名函数）
window.hidePreviewModal = function() {
    window.closePreviewModal();
};

// 加载文件列表
// 解码UTF-8编码的字符串
function decodeUTF8(str) {
    try {
        // 如果字符串包含编码错误，尝试解码
        if (str.includes('?') || str.includes('') || /[\x00-\x1F]/.test(str)) {
            return decodeURIComponent(escape(str));
        }
        return str;
    } catch (e) {
        console.error('解码失败:', e);
        return str;
    }
}

// 改进的文件名解码函数
function decodeFileName(str) {
    if (!str) return '未知文件';
    
    // 如果字符串看起来正常，直接返回
    if (/^[\x20-\x7E]+$/.test(str) && !str.includes('?')) {
        return str;
    }
    
    // 尝试不同的解码方法
    try {
        // 方法1: 直接返回
        if (/^[\u4e00-\u9fff\w\s\-\._()]+$/.test(str)) {
            return str;
        }
        
        // 方法2: 尝试URI解码
        try {
            return decodeURIComponent(escape(str));
        } catch (e) {
            // 继续尝试其他方法
        }
        
        // 方法3: 尝试不同的编码
        const encodings = ['utf-8', 'gbk', 'gb2312', 'cp1252'];
        for (let encoding of encodings) {
            try {
                const bytes = new TextEncoder(encoding).encode(str);
                return new TextDecoder('utf-8', { fatal: false }).decode(bytes);
            } catch (e) {
                continue;
            }
        }
        
        // 方法4: 清理乱码字符
        return str.replace(/[^\u4e00-\u9fff\w\s\-\._()]/g, '').trim();
        
    } catch (e) {
        console.error('文件名解码失败:', e);
        return str.replace(/[^\u4e00-\u9fff\w\s\-\._()]/g, '').trim();
    }
}

window.loadFiles = function() {
    window.addOrUpdateLog('📁 正在加载文件列表...', 'info');
    
    const fileList = document.getElementById('file-list');
    if (!fileList) {
        window.addOrUpdateLog('❌ 找不到文件列表容器', 'error');
        return;
    }
    
    fetch('/api/files')
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return response.json();
        })
        .then(data => {
            // 清空现有列表
            fileList.innerHTML = '';
            
            const items = data.items || [];
            if (items.length === 0) {
                fileList.innerHTML = '<li>暂无文件</li>';
                window.addOrUpdateLog('📁 文件列表为空', 'info');
                return;
            }
            
            // 渲染文件列表
            items.forEach(item => {
                const fileItem = document.createElement('li');
                fileItem.className = 'file-item';
                
                const fileName = decodeFileName(item.name) || '未知文件';
                const filePath = item.path || '';
                const fileSize = window.formatFileSize(item.size || 0);
                
                // 对文件名进行HTML转义
                const escapedFileName = fileName.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                
                fileItem.innerHTML = `
                    <div class="file-info">
                        <input type="checkbox" class="file-checkbox" data-file="${escapedFileName}" onchange="updateSelectedFiles()">
                        <span class="file-name">${escapedFileName}</span>
                        <span class="file-size">${fileSize}</span>
                    </div>
                    <div class="file-actions">
                        <button data-filepath="${encodeURIComponent(filePath)}" class="btn-preview">预览</button>
                    </div>
                `;
                
                fileItem.querySelector('.btn-preview').addEventListener('click', function() {
                    var fp = decodeURIComponent(this.getAttribute('data-filepath'));
                    window.previewFile(fp);
                });
                
                // 监听复选框变化来更新选中状态
                const checkbox = fileItem.querySelector('.file-checkbox');
                checkbox.addEventListener('change', function() {
                    if (this.checked) {
                        fileItem.classList.add('selected');
                    } else {
                        fileItem.classList.remove('selected');
                    }
                });
                
                fileList.appendChild(fileItem);
            });
            
            window.addOrUpdateLog(`✅ 文件列表加载成功: ${items.length} 个文件`, 'success');
        })
        .catch(error => {
            window.addOrUpdateLog(`❌ 加载文件列表失败: ${error.message}`, 'error');
            const fileList = document.getElementById('file-list');
            if (fileList) {
                fileList.innerHTML = '<li>加载文件列表失败</li>';
            }
        });
};

// 选择文件进行处理
window.selectFileForProcessing = function(filePath, fileName) {
    const fileInput = document.getElementById('file-input');
    const selectedFiles = document.getElementById('selected-files');
    const processBtn = document.getElementById('process-btn');
    
    // 模拟文件选择
    selectedFiles.textContent = fileName;
    processBtn.disabled = false;
    
    window.addOrUpdateLog(`✅ 已选择文件: ${fileName}`, 'success');
    
    // 滚动到处理选项区域
    document.querySelector('.panel').scrollIntoView({ behavior: 'smooth' });
};

// 初始化全选功能
document.getElementById('select-all')?.addEventListener('change', function() {
    const isChecked = this.checked;
    const checkboxes = document.querySelectorAll('.file-checkbox');
    
    checkboxes.forEach(checkbox => {
        checkbox.checked = isChecked;
    });
    
    window.updateSelectedFiles();
});

window.helpData = {
    'file-config': {
        title: '📁 文件配置 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>文件配置面板用于管理要处理的 CSV 文件。您可以浏览目录中的 CSV 文件并选择需要处理的目标文件。</p>
            </div>
            <div class="help-section">
                <h4>操作步骤</h4>
                <ol>
                    <li><strong>设置输入目录</strong> — 在顶部输入框中填写 CSV 文件所在目录路径（默认为当前目录 <code>.</code>），点击「刷新」按钮加载文件列表。</li>
                    <li><strong>浏览文件</strong> — 文件列表会显示目录下所有 CSV 文件的名称和大小。</li>
                    <li><strong>选择文件</strong> — 勾选文件名前的复选框来选择要处理的文件。可以使用「全选所有」和「清除选择」快捷操作。</li>
                    <li><strong>预览文件</strong> — 点击文件右侧的「预览」按钮，可以在弹窗中查看文件内容和字段信息。</li>
                </ol>
            </div>
            <div class="help-section">
                <h4>注意事项</h4>
                <ul>
                    <li>仅支持 <code>.csv</code> 格式文件</li>
                    <li>底部会显示已选择文件数量和总大小</li>
                    <li>修改输入目录后需要点击「刷新」重新加载</li>
                </ul>
            </div>`
    },
    'process-options': {
        title: '⚙️ 处理选项 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>处理选项面板包含字段选择、过滤策略、高级设置三个配置区域，用于控制 CSV 数据的处理方式。</p>
            </div>
            <div class="help-section">
                <h4>操作流程</h4>
                <ol>
                    <li>先在左侧「文件配置」面板勾选并预览文件，系统会自动扫描字段</li>
                    <li>在「① 选择需要处理的字段」中勾选要处理的字段</li>
                    <li>在「② 过滤策略」中选择需要的过滤方式</li>
                    <li>在「③ 高级设置」中配置翻译、裁剪等参数</li>
                    <li>点击「④ 启动任务管线」开始处理</li>
                </ol>
            </div>
            <div class="help-section">
                <h4>注意事项</h4>
                <ul>
                    <li>必须先预览文件，字段选择区域才会加载可用字段</li>
                    <li>各区域的详细帮助请点击对应的「？帮助」按钮</li>
                </ul>
            </div>`
    },
    'field-select': {
        title: '① 字段选择 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>选择需要处理的 CSV 字段（列）。只有被勾选的字段才会被管线处理，未勾选的字段将被忽略。</p>
            </div>
            <div class="help-section">
                <h4>操作步骤</h4>
                <ol>
                    <li><strong>加载字段</strong> — 先在左侧文件列表中点击某个文件的「预览」按钮，系统会自动扫描该文件的所有字段并显示在此处。</li>
                    <li><strong>勾选字段</strong> — 默认所有字段都被勾选。取消勾选不需要处理的字段。</li>
                    <li><strong>全选/取消全选</strong> — 使用上方的快捷按钮批量操作。</li>
                    <li><strong>确认选择</strong> — 下方显示当前已选字段数量，确认无误后即可启动管线。</li>
                </ol>
            </div>
            <div class="help-section">
                <h4>注意事项</h4>
                <ul>
                    <li>字段列表来源于最近一次预览的文件</li>
                    <li>如果要处理多个文件，请确保它们的字段结构一致</li>
                    <li>至少需要选择 1 个字段才能启动管线</li>
                </ul>
            </div>`
    },
    'filter-strategy': {
        title: '② 过滤策略 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>过滤策略决定了数据处理过程中如何过滤和清洗内容。可以组合使用多种过滤方式。</p>
            </div>
            <div class="help-section">
                <h4>各选项说明</h4>
                <ul>
                    <li><strong>聚类过滤（默认开启）</strong> — 使用聚类算法对相似内容进行分组，自动去重和归并重复/近似数据。适用于大量重复邮件或文本的场景。</li>
                    <li><strong>超长发件人（默认开启）</strong> — 检测并过滤发件人地址异常长的邮件，这类邮件通常是垃圾邮件或自动生成的通知邮件。</li>
                    <li><strong>规则库过滤（默认关闭）</strong> — 使用预定义的规则库进行内容过滤，包括关键词黑名单、格式匹配等。开启后处理速度会稍慢。</li>
                </ul>
            </div>
            <div class="help-section">
                <h4>推荐设置</h4>
                <p>一般场景建议保持默认（聚类过滤 + 超长发件人），如需更严格的过滤可额外开启规则库过滤。</p>
            </div>`
    },
    'advanced-settings': {
        title: '③ 高级设置 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>高级设置用于配置翻译行为、处理后端、文件分割等细节参数。</p>
            </div>
            <div class="help-section">
                <h4>各选项说明</h4>
                <ul>
                    <li><strong>翻译模式：</strong>
                        <ul>
                            <li><code>跳过翻译</code> — 不进行翻译，保持原始语言（默认）</li>
                            <li><code>原字段追加</code> — 在原文本后追加翻译内容，用分隔符标记</li>
                            <li><code>新建列 (_zh)</code> — 新增一个 <code>_zh</code> 后缀的列存放翻译结果</li>
                        </ul>
                    </li>
                    <li><strong>后端：</strong>
                        <ul>
                            <li><code>Azure OpenAI</code> — 使用 Azure 云端翻译服务，翻译质量高但需要网络和 API 密钥（默认）</li>
                            <li><code>NLLB (本地)</code> — 使用本地 NLLB 模型翻译，无需网络但需要本地部署模型</li>
                            <li><code>NLLB (本地极速)</code> — 使用超高速字典翻译服务，速度可达 13,000+ 行/s，适合大批量翻译（推荐）</li>
                        </ul>
                    </li>
                    <li><strong>自动分割大文件（默认开启）</strong> — 当 CSV 文件超过一定大小时，自动分割为多个小文件并行处理，提高处理速度。</li>
                    <li><strong>正文裁剪（默认 325）</strong> — 对过长的文本字段进行截断，只保留前 N 个字符。设为 0 则不裁剪。适当裁剪可显著提高处理速度。</li>
                </ul>
            </div>`
    },
    'system-log': {
        title: '📋 系统日志 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>系统日志面板实时显示任务管线的运行状态、进度和错误信息。</p>
            </div>
            <div class="help-section">
                <h4>日志类型</h4>
                <ul>
                    <li><strong>ℹ️ 信息（蓝色）</strong> — 普通状态信息，如任务启动、进度更新等</li>
                    <li><strong>✅ 成功（绿色）</strong> — 操作成功完成</li>
                    <li><strong>⚠️ 警告（黄色）</strong> — 非致命问题，任务会继续执行</li>
                    <li><strong>❌ 错误（红色）</strong> — 严重错误，任务可能中断</li>
                </ul>
            </div>
            <div class="help-section">
                <h4>进度条</h4>
                <p>日志面板上方的进度条显示当前任务的总体进度（0% → 100%），任务完成后会停止更新。</p>
            </div>
            <div class="help-section">
                <h4>常见问题</h4>
                <ul>
                    <li>如果长时间没有新日志，可能是任务正在处理大量数据</li>
                    <li>出现红色错误日志时，请根据提示信息检查配置或文件格式</li>
                </ul>
            </div>`
    },
    'data-preview': {
        title: '👁️ 数据预览 — 帮助',
        content: `
            <div class="help-section">
                <h4>功能说明</h4>
                <p>数据预览弹窗用于在处理前查看 CSV 文件的内容，帮助您确认数据格式和选择需要的字段。</p>
            </div>
            <div class="help-section">
                <h4>操作步骤</h4>
                <ol>
                    <li><strong>打开预览</strong> — 在文件列表中点击某个文件的「预览」按钮。</li>
                    <li><strong>查看字段</strong> — 弹窗顶部「字段选择」区域显示文件的所有列名，勾选/取消勾选控制显示哪些列。</li>
                    <li><strong>调整行数</strong> — 在「预览控制」区域修改预览行数（1~100），点击「刷新预览」重新加载。</li>
                    <li><strong>查看数据</strong> — 下方表格展示选中字段的前 N 行数据。</li>
                    <li><strong>关闭预览</strong> — 点击右上角 × 按钮关闭弹窗。</li>
                </ol>
            </div>
            <div class="help-section">
                <h4>注意事项</h4>
                <ul>
                    <li>预览只加载指定行数的数据，不会加载整个文件</li>
                    <li>取消勾选某个字段后，预览表格会自动刷新（有 0.5 秒延迟）</li>
                    <li>预览时选中的字段会自动同步到处理面板的「字段选择」区域</li>
                    <li>长文本会被截断显示，完整内容请查看原始文件</li>
                </ul>
            </div>`
    }
};

window.showHelp = function(helpId) {
    const modal = document.getElementById('help-modal');
    const titleEl = document.getElementById('help-modal-title');
    const bodyEl = document.getElementById('help-modal-body');
    if (!modal || !titleEl || !bodyEl) return;

    const data = window.helpData[helpId];
    if (!data) {
        titleEl.textContent = '帮助中心';
        bodyEl.innerHTML = '<p>暂无此功能的帮助信息</p>';
    } else {
        titleEl.textContent = data.title;
        bodyEl.innerHTML = data.content;
    }

    modal.classList.remove('hidden');
    modal.classList.add('active');
};

window.hideHelpModal = function() {
    const modal = document.getElementById('help-modal');
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('active');
};

window.toggleTips = function() {
    console.log('toggleTips called');
    const content = document.querySelector('.tips-content');
    const btn = document.querySelector('#toggleTipsBtn');
    if (!content || !btn) return;
    var isHidden = content.style.display === 'none';
    if (isHidden) {
        content.style.display = '';
        btn.textContent = '隐藏提示';
    } else {
        content.style.display = 'none';
        btn.textContent = '显示提示';
    }
};

// 备用函数 - 确保在HTML onclick中可用
window.toggleTipsDirect = function() {
    console.log('toggleTipsDirect called');
    window.toggleTips();
};

window.startPipeline = async function() {
    console.log('=== 开始启动任务管线 ===');
    
    const selectedFiles = window.updateSelectedFiles();
    console.log('选中的文件:', selectedFiles);
    
    if (!selectedFiles || selectedFiles.length === 0) {
        window.addOrUpdateLog('❌ 请先选择要处理的CSV文件', 'error');
        console.error('没有选择文件');
        return;
    }

    const columnCheckboxes = document.querySelectorAll('#column-checkboxes input[type="checkbox"]:checked');
    const columns = Array.from(columnCheckboxes).map(cb => cb.value);
    console.log('选择的列:', columns);
    
    if (columns.length === 0) {
        window.addOrUpdateLog('❌ 请先选择要处理的字段', 'error');
        console.error('没有选择列');
        return;
    }

    const trimLength = parseInt(document.getElementById('trim_length')?.value) || 325;
    const translateMode = document.getElementById('translate_mode')?.value || '跳过翻译';
    const backend = document.getElementById('backend')?.value || 'azure';
    const useCluster = document.getElementById('use_cluster')?.checked ?? true;
    const useLongSender = document.getElementById('use_long_sender')?.checked ?? true;
    const useRules = document.getElementById('use_rules')?.checked ?? false;
    const doSplit = document.getElementById('do_split')?.checked ?? true;

    const startBtn = document.getElementById('start-btn');
    if (startBtn) {
        startBtn.disabled = true;
        startBtn.textContent = '处理中...';
    }

    window.addOrUpdateLog('🚀 正在启动任务管线...', 'info');
    console.log('准备发送请求...');

    try {
        const files = selectedFiles.map(fileName => ({
            name: fileName,
            path: `.\\${fileName}`
        }));
        
        console.log('发送请求到 /api/run');

        const res = await fetch('/api/run', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_dir: '.',
                columns: columns,
                trim_length: trimLength,
                translate_mode: translateMode,
                backend: backend,
                use_cluster: useCluster,
                use_long_sender: useLongSender,
                use_rules: useRules,
                do_split: doSplit,
                files: files
            })
        });

        console.log('收到响应，状态码:', res.status);
        
        const data = await res.json();
        console.log('响应数据:', data);
        
        if (!res.ok) {
            throw new Error(data.detail || data.error || `启动失败 (${res.status})`);
        }

        window.addOrUpdateLog('✅ 任务管线已启动', 'success');
        console.log('启动成功，开始轮询状态');
        window.pollStatus();
    } catch (err) {
        console.error('启动失败:', err);
        window.addOrUpdateLog(`❌ 启动失败: ${err.message}`, 'error');
        if (startBtn) {
            startBtn.disabled = false;
            startBtn.textContent = '④ 启动任务管线';
        }
    }
};

window.pollStatus = function() {
    let lastLogId = 0;
    let retryCount = 0;
    const maxRetries = 3;

    const poll = async () => {
        try {
            const res = await fetch(`/api/status?after_id=${lastLogId}`);
            if (!res.ok) {
                console.warn(`API请求失败: ${res.status}`);
                if (res.status >= 500) {
                    retryCount++;
                    if (retryCount < maxRetries) {
                        setTimeout(poll, 2000);
                    }
                }
                return;
            }
            
            const data = await res.json();
            retryCount = 0;

            if (data.logs && data.logs.length > 0) {
                data.logs.forEach(log => {
                    const type = log.level?.toLowerCase() === 'error' ? 'error' :
                                 log.level?.toLowerCase() === 'warning' ? 'warning' : 'info';
                    window.addOrUpdateLog(log.message || log.msg || JSON.stringify(log), type);
                });
                lastLogId = data.logs[data.logs.length - 1].id || lastLogId;
            }

            const progressBar = document.querySelector('#progress-bar .progress-fill');
            if (progressBar && data.progress !== undefined) {
                progressBar.style.width = `${data.progress}%`;
                const progressText = document.getElementById('progress-text');
                if (progressText) {
                    progressText.textContent = `${data.progress}%`;
                }
            }

            // 显示当前操作步骤
            const currentOpDiv = document.getElementById('current-operation');
            const currentOpText = document.getElementById('current-operation-text');
            if (data.running && data.current_operation) {
                currentOpDiv.style.display = 'block';
                currentOpText.textContent = data.message || `正在执行: ${data.current_operation}`;
                window.addOrUpdateLog(data.message || `正在执行: ${data.current_operation}`, 'info');
            } else if (!data.running) {
                currentOpDiv.style.display = 'none';
            }

            const cancelBtn = document.getElementById('cancel-btn');
            const startBtn = document.getElementById('start-btn');

            if (data.running) {
                if (cancelBtn) {
                    cancelBtn.classList.remove('hidden');
                }
                if (startBtn) {
                    startBtn.disabled = true;
                }
                setTimeout(poll, 1000);
            } else {
                if (cancelBtn) {
                    cancelBtn.classList.add('hidden');
                }
                if (startBtn) {
                    startBtn.disabled = false;
                    startBtn.textContent = '④ 启动任务管线';
                }
                window.addOrUpdateLog(
                    data.error ? `❌ 任务失败: ${data.error}` : '✅ 任务管线执行完成！',
                    data.error ? 'error' : 'success'
                );
                
                // 显示打开结果文件夹按钮
                if (!data.error) {
                    const openBtn = document.getElementById('open-folder-btn');
                    if (openBtn) {
                        openBtn.classList.remove('hidden');
                        window.addOrUpdateLog('📂 点击下方"打开结果文件夹"按钮查看处理结果', 'info');
                    }
                }
            }
        } catch (err) {
            console.error('轮询状态失败:', err);
            retryCount++;
            if (retryCount < maxRetries) {
                setTimeout(poll, 2000);
            } else {
                window.addOrUpdateLog(`⚠️ 连接服务器失败，请检查网络连接`, 'warning');
            }
        }
    };

    poll();
};

window.openResultFolder = async function(outputDir) {
    try {
        const res = await fetch('/api/open_folder', { method: 'POST' });
        const data = await res.json();
        if (res.ok) {
            window.addOrUpdateLog('📁 已自动打开结果文件夹', 'success');
        } else {
            window.addOrUpdateLog(`❌ 打开文件夹失败: ${data.detail || '未知错误'}`, 'error');
        }
    } catch (err) {
        window.addOrUpdateLog(`❌ 打开文件夹失败: ${err.message}`, 'error');
    }
};

function initApp() {
    console.log('初始化应用程序...');
    
    const startBtn = document.getElementById('start-btn');
    if (startBtn) {
        startBtn.removeEventListener('click', window.startPipeline);
        startBtn.addEventListener('click', window.startPipeline);
        console.log('✅ 启动按钮事件已绑定');
    } else {
        console.error('❌ 找不到启动按钮');
    }

    const cancelBtn = document.getElementById('cancel-btn');
    if (cancelBtn) {
        cancelBtn.removeEventListener('click', window.cancelPipeline);
        cancelBtn.addEventListener('click', window.cancelPipeline);
        console.log('✅ 取消按钮事件已绑定');
    }

    var refreshBtn = document.getElementById('refresh-files');
    if (refreshBtn) {
        refreshBtn.removeEventListener('click', window.loadFiles);
        refreshBtn.addEventListener('click', window.loadFiles);
        console.log('✅ 刷新按钮事件已绑定');
    }

    window.addOrUpdateLog('页面加载完成，正在初始化...', 'info');
    
    setTimeout(function() {
        window.loadFiles();
    }, 500);
}

// 全局错误处理
window.onerror = function(message, source, lineno, colno, error) {
    console.error('JavaScript 错误:', message, '行号:', lineno, '列号:', colno);
    window.addOrUpdateLog(`❌ JavaScript 错误: ${message}`, 'error');
    return false;
};

// 页面加载完成后初始化
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initApp);
} else {
    // DOM已经加载完成，直接初始化
    initApp();
}

window.cancelPipeline = async function() {
    const cancelBtn = document.getElementById('cancel-btn');
    if (cancelBtn) {
        cancelBtn.disabled = true;
        cancelBtn.textContent = '正在取消...';
    }

    try {
        const res = await fetch('/api/cancel', { method: 'POST' });
        if (!res.ok) {
            throw new Error('取消失败');
        }
        window.addOrUpdateLog('❌ 任务已取消', 'warning');
    } catch (err) {
        window.addOrUpdateLog(`❌ 取消失败: ${err.message}`, 'error');
    }

    if (cancelBtn) {
        cancelBtn.disabled = false;
        cancelBtn.classList.add('hidden');
    }

    const startBtn = document.getElementById('start-btn');
    if (startBtn) {
        startBtn.disabled = false;
        startBtn.textContent = '④ 启动任务管线';
    }
};