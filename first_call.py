import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 把 .env 里的变量读进环境变量

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise SystemExit("没读到 DEEPSEEK_API_KEY，请检查 .env 是否存在且格式为 DEEPSEEK_API_KEY=sk-xxx")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com",
)

response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[
        {"role": "system", "content": "你是一个耐心的编程入门老师。"},
        {"role": "user", "content": "请用三句话向零基础的同学解释什么是 Agent。"},
    ],
)

print(response.choices[0].message.content)
print("----- token 用量 -----")
print(response.usage)