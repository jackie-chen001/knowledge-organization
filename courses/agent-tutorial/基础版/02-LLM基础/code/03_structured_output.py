"""结构化输出：让模型提取订票信息并输出 JSON。

运行：python3 02-LLM基础/code/03_structured_output.py
"""

import json
import os
import re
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

client = OpenAI(api_key=api_key, base_url=base_url)

SYSTEM_PROMPT = """你是一个信息提取助手。
从用户消息中提取订票信息，只输出 JSON，不要输出任何解释、Markdown 代码块或其他文字。

JSON 格式：
{
  "intent": "book_train" 或 "unknown",
  "from": "出发城市，没有则为 null",
  "to": "目的城市，没有则为 null",
  "date": "日期原文，没有则为 null",
  "time": "时间，24 小时制，没有则为 null"
}
"""


def parse_json(text: str) -> dict | None:
    """尽最大努力从模型输出中解析 JSON。"""
    text = text.strip()

    # 去掉 Markdown 代码块标记
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 截取第一个 { 到最后一个 }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None

    return None


def validate(data: dict) -> list[str]:
    """检查字段是否符合预期。"""
    errors: list[str] = []

    if data.get("intent") not in {"book_train", "unknown"}:
        errors.append("intent 必须是 book_train 或 unknown")

    for field in ("from", "to", "date", "time"):
        value = data.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(f"{field} 必须是字符串或 null")

    return errors


def extract(user_text: str, max_retries: int = 2) -> tuple[dict | None, str]:
    """调用模型提取信息，解析失败时把错误反馈给模型重试。"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    raw = ""
    for attempt in range(1, max_retries + 2):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0,
        )
        raw = response.choices[0].message.content or ""
        data = parse_json(raw)

        if data is not None:
            errors = validate(data)
            if not errors:
                print(f"第 {attempt} 次尝试：解析成功")
                return data, raw
            print(f"第 {attempt} 次尝试：字段校验失败 {errors}")
        else:
            print(f"第 {attempt} 次尝试：不是合法 JSON")

        # 把错误反馈给模型，要求重试
        messages.append({"role": "assistant", "content": raw})
        messages.append(
            {
                "role": "user",
                "content": "上面的输出不是合法 JSON 或字段不符合要求。"
                "请只输出 JSON，不要任何其他内容。",
            }
        )

    return None, raw


def main() -> None:
    text = "我明天下午 3 点从杭州去上海，帮我订一张高铁票。"
    print("用户输入：", text)
    print("-" * 40)

    data, raw = extract(text)

    print("-" * 40)
    print("模型原始输出：")
    print(raw)
    print("-" * 40)

    if data is None:
        print("最终解析失败，请检查 Prompt 或更换模型。")
        return

    print("解析后的数据：")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
