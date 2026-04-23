import os
os.environ['AZURE_OPENAI_KEY'] = 'sk-xaIvxQwWNIcxNcEwAcAZA6tCdHUrfYN0hsQQfKqCn0A3SRsO'
os.environ['AZURE_OPENAI_ENDPOINT'] = 'https://api.oaiproxy.com'
print('Azure API已设置')
print('KEY:', os.environ.get('AZURE_OPENAI_KEY', '')[:20])
print('ENDPOINT:', os.environ.get('AZURE_OPENAI_ENDPOINT'))