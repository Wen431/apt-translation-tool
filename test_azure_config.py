from azure_translator import AzureTranslator
import os

# 清理可能存在的环境变量，确保测试的是硬编码值
if "AZURE_OPENAI_ENDPOINT" in os.environ: del os.environ["AZURE_OPENAI_ENDPOINT"]
if "AZURE_OPENAI_KEY" in os.environ: del os.environ["AZURE_OPENAI_KEY"]

try:
    translator = AzureTranslator()
    print("✅ 初始化成功!")
    print(f"Endpoint: {translator.endpoint}")
    print(f"Key: {translator.api_key[:10]}...")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
