"""流式输出演示：让回答一个字一个字出现。

运行：python3 02-LLM基础/code/02_stream_demo.py
"""

import os
import sys
import time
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

    start = time.time()
    first_token_at = None
    parts: list[str] = []

    stream = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你是一个简洁的助手。"},
            {"role": "user", "content": "用三句话介绍杭州，每句话不超过 30 个字。"},
        ],
        temperature=0.7,
        stream=True,
    )

    # 在终端区域打印一个标题，随后逐字输出
    print("模型回答：", end="", flush=True)

    for chunk in stream:
        if not chunk.choices:
            continue

        delta = chunk.choices[0].delta
        if delta.content:
            if first_token_at is None:
                first_token_at = time.time() - start
            parts.append(delta.content)
            print(delta.content, end="", flush=True)

    total = time.time() - start
    print("\n" + "-" * 40)

    if first_token_at is not None:
        print(f"首 Token 延迟：{first_token_at:.2f} 秒")
    print(f"总耗时：{total:.2f} 秒")
    print(f"回答长度：{len(''.join(parts))} 字")


if __name__ == "__main__":
    main()
