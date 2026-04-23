import os
os.environ['AZURE_OPENAI_KEY'] = 'sk-xaIvxQwWNIcxNcEwAcAZA6tCdHUrfYN0hsQQfKqCn0A3SRsO'
os.environ['AZURE_OPENAI_ENDPOINT'] = 'https://api.oaiproxy.com'

from azure_translator import AzureTranslator

translator = AzureTranslator()
result = translator.translate("Hello World, this is a test message")
print("翻译结果:", result)