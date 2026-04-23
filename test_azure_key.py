import os
os.environ['AZURE_OPENAI_KEY'] = 'sk-cp-PIGRCbLy2aTNWPTwlzkGSNNojkKjwMTkOsOo0hl4h0CXEAbzdiaWVzy8X7kmpZopLGsXDnzSyQeqJ7nPzYhHRUaYgWhn4FXumlEJsAuqj4RGLU6HYvLtWB8'

from azure_translator import AzureTranslator

translator = AzureTranslator()
result = translator.translate("Hello World, this is a test message for translation")
print("翻译结果:", result)