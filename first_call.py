# 导入 os 模块，用来读取环境变量
import os

# 从 dotenv 库导入 load_dotenv，作用是读取本地 .env 文件
from dotenv import load_dotenv
# 从 openai 库导入 OpenAI 客户端（DeepSeek 兼容 OpenAI 接口，所以直接用这个）
from openai import OpenAI

# 加载当前目录下的 .env 文件，把里面配置的键值读到系统环境变量
load_dotenv()

# 从环境变量里取出名字叫 DEEPSEEK_API_KEY 的值
api_key = os.getenv("DEEPSEEK_API_KEY")
# 判断：如果没有拿到密钥，直接退出程序并提示
if not api_key:
    raise SystemExit("没读到 DEEPSEEK_API_KEY，请检查 .env 是否存在且格式为 DEEPSEEK_API_KEY=sk-xxx")

# 创建客户端实例
client = OpenAI(
    api_key=api_key,          # 传入 DeepSeek 的密钥
    base_url="https://api.deepseek.com",  # 指定 DeepSeek 的接口地址
)

# 调用对话接口
response = client.chat.completions.create(
    model="deepseek-flash",   # 指定使用的模型名称
    messages=[
        # system：给模型设定角色、规则
        {"role": "system", "content": "你是一个耐心的编程入门老师。"},
        # user：用户提问内容
        {"role": "user", "content": "请用三句话向零基础的同学解释什么是 Agent。"},
    ],
)

# 打印模型返回的回答内容
print(response.choices[0].message.content)
print("----- token 用量 -----")
# 打印本次请求消耗的 token 统计（输入、输出 token 数量）
print(response.usage)
