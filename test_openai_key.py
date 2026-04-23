import os
os.environ['OPENAI_API_KEY'] = 'sk-cp-PIGRCbLy2aTNWPTwlzkGSNNojkKjwMTkOsOo0hl4h0CXEAbzdiaWVzy8X7kmpZopLGsXDnzSyQeqJ7nPzYhHRUaYgWhn4FXumlEJsAuqj4RGLU6HYvLtWB8'

from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Translate to Simplified Chinese"},
            {"role": "user", "content": "Hello World, this is a test message"}
        ]
    )
    print("翻译结果:", response.choices[0].message.content)
except Exception as e:
    print("错误:", e)