"""第一次调用大模型 API。

运行前：在课程根目录把 .env.example 复制为 .env，并填入 LLM_API_KEY。
运行：python3 02-LLM基础/code/01_first_call.py
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

api_key = os.getenv("LLM_API_KEY", "").strip()
base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com").strip()
model = os.getenv("LLM_MODEL", "deepseek-chat").strip()

if not api_key:
    sys.exit("未找到 LLM_API_KEY，请先在课程根目录配置 .env 文件。")


def main() -> None:
    client = OpenAI(api_key=api_key, base_url=base_url)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "你是一个耐心的编程老师，回答尽量简短。",
            },
            {
                "role": "user",
                "content": "用一句话解释什么是大语言模型。",
            },
        ],
        temperature=0.7,
    )

    print("模型回答：")
    print(response.choices[0].message.content)
    print("-" * 40)

    usage = response.usage
    if usage:
        print(
            f"Token 用量：输入 {usage.prompt_tokens}，"
            f"输出 {usage.completion_tokens}，"
            f"合计 {usage.total_tokens}"
        )


if __name__ == "__main__":
    main()
