import os
os.environ['OPENAI_API_KEY'] = 'sk-xaIvxQwWNIcxNcEwAcAZA6tCdHUrfYN0hsQQfKqCn0A3SRsO'

from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Translate to Simplified Chinese"},
        {"role": "user", "content": "Hello World, this is a test message"}
    ]
)

print("翻译结果:", response.choices[0].message.content)