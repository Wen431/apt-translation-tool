import requests
import json

print("测试字段选择和翻译功能")
print("=" * 50)

# 测试1: 使用正确的字段
data = {
    'files': [{'name': 'APT 确定(腾蛟新增）-20260407_102248 (1).csv', 'path': '.\\APT 确定(腾蛟新增）-20260407_102248 (1).csv'}],
    'columns': ['sender', 'rcpt', 'subject', 'content'],  # 正确的列名
    'trim_length': 325,
    'translate_mode': '跳过翻译',
    'backend': 'azure',
    'use_cluster': True,
    'use_long_sender': True,
    'use_rules': False,
    'do_split': True
}

print("\n发送请求:")
print(f"选择的列: {data['columns']}")

r = requests.post('http://localhost:3000/api/run', json=data)
print(f"\n启动响应: {r.json()}")

import time
for i in range(10):
    time.sleep(1)
    r = requests.get('http://localhost:3000/api/status')
    status = r.json()
    print(f"[{i+1}秒] 进度: {status['progress']}% - {status['message']}")
    if not status['running']:
        print("\n任务已完成！")
        
        # 显示详细信息
        print("\n处理详情:")
        for key, value in status.get('details', {}).items():
            print(f"  {key}: {value}")
        
        print(f"\n结果文件:")
        for result in status.get('results', []):
            print(f"  输入: {result['input']}")
            print(f"  输出: {result['output']}")
            print(f"  列: {result['columns']}")
            print(f"  行数: {result['rows']}")
        break
