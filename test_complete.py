import requests
import json
import time

print("测试完整功能：字段选择 + 翻译")
print("=" * 60)

# 测试：选择特定字段 + 翻译
data = {
    'files': [{'name': 'APT 确定(腾蛟新增）-20260407_102248 (1).csv', 'path': '.\\APT 确定(腾蛟新增）-20260407_102248 (1).csv'}],
    'columns': ['sender', 'rcpt', 'subject', 'content'],  # 明确选择这4个字段
    'trim_length': 325,
    'translate_mode': '翻译为中文',  # 启用翻译
    'backend': 'azure',
    'use_cluster': True,
    'use_long_sender': True,
    'use_rules': False,
    'do_split': True
}

print("\n发送请求:")
print(f"选择的列: {data['columns']}")
print(f"翻译模式: {data['translate_mode']}")

r = requests.post('http://localhost:3000/api/run', json=data)
print(f"\n启动响应: {r.json()}")

for i in range(15):
    time.sleep(1)
    r = requests.get('http://localhost:3000/api/status')
    status = r.json()
    print(f"[{i+1}秒] 进度: {status['progress']}% - {status['message']}")
    if not status['running']:
        print("\n任务已完成！")
        
        print("\n处理详情:")
        for key, value in status.get('details', {}).items():
            print(f"  {key}: {value}")
        
        print(f"\n结果文件:")
        for result in status.get('results', []):
            print(f"  输入: {result['input']}")
            print(f"  输出: {result['output']}")
            print(f"  选择的列数: {result['columns']}")
            print(f"  处理行数: {result['rows']}")
            print(f"  完成的操作: {result['operations']}")
        break
