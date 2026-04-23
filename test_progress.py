import requests
import json
import time

print("测试进度显示功能")
print("=" * 50)

data = {
    'files': [{'name': 'test_small.csv', 'path': '.\\test_small.csv'}],
    'columns': ['sender', 'rcpt'],
    'trim_length': 325,
    'translate_mode': '跳过翻译',
    'backend': 'azure',
    'use_cluster': True,
    'use_long_sender': True,
    'use_rules': False,
    'do_split': True
}

print("\n启动任务...")
r = requests.post('http://localhost:3000/api/run', json=data)
print(f"启动响应: {r.json()}")

print("\n每秒检查进度:")
for i in range(10):
    time.sleep(1)
    r = requests.get('http://localhost:3000/api/status')
    status = r.json()
    print(f"[{i+1}秒] 进度: {status['progress']}% - {status['message']}")
    if not status['running']:
        print("\n任务已完成！")
        break

print("\n最终状态:")
print(json.dumps(status, ensure_ascii=False, indent=2))
