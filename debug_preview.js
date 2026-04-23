// 调试版本的预览函数
window.debugPreviewFile = async function(file_path) {
    console.log('=== 调试预览开始 ===');
    console.log('文件路径:', file_path);
    
    if (!file_path) {
        console.error('错误: 文件路径为空');
        return;
    }
    
    try {
        // 步骤1: 测试服务器连接
        console.log('步骤1: 测试服务器连接...');
        const healthResponse = await fetch('http://localhost:8899/health');
        console.log('健康检查状态:', healthResponse.status);
        if (!healthResponse.ok) {
            throw new Error(`服务器连接失败: ${healthResponse.status}`);
        }
        
        // 步骤2: 获取列信息
        console.log('步骤2: 获取列信息...');
        const columnsUrl = `/api/columns?file_path=${encodeURIComponent(file_path)}`;
        console.log('列信息URL:', columnsUrl);
        
        const columnsResponse = await fetch(columnsUrl);
        console.log('列信息响应状态:', columnsResponse.status);
        
        if (!columnsResponse.ok) {
            throw new Error(`列信息请求失败: ${columnsResponse.status} ${columnsResponse.statusText}`);
        }
        
        const columnsData = await columnsResponse.json();
        console.log('列信息数据:', columnsData);
        
        // 步骤3: 获取预览数据
        console.log('步骤3: 获取预览数据...');
        const selectedColumns = columnsData.columns.slice(0, 3); // 选择前3列
        const previewUrl = `/api/preview?file_path=${encodeURIComponent(file_path)}&preview_rows=5&selected_columns=${selectedColumns.join(',')}`;
        console.log('预览URL:', previewUrl);
        
        const previewResponse = await fetch(previewUrl);
        console.log('预览响应状态:', previewResponse.status);
        
        if (!previewResponse.ok) {
            throw new Error(`预览数据请求失败: ${previewResponse.status} ${previewResponse.statusText}`);
        }
        
        const previewData = await previewResponse.json();
        console.log('预览数据:', previewData);
        
        console.log('=== 调试预览成功 ===');
        return previewData;
        
    } catch (error) {
        console.error('=== 调试预览失败 ===');
        console.error('错误信息:', error.message);
        console.error('错误堆栈:', error.stack);
        return null;
    }
};

// 测试函数
window.testDebugPreview = function() {
    console.log('开始测试调试预览...');
    window.debugPreviewFile('correct_big_test.csv')
        .then(data => {
            if (data) {
                console.log('测试成功!');
            } else {
                console.log('测试失败!');
            }
        })
        .catch(error => {
            console.error('测试异常:', error);
        });
};