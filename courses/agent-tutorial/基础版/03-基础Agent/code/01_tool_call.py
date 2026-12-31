"""单次工具调用演示：模型返回 tool_calls，程序执行后回填。

运行：python3 03-基础Agent/code/01_tool_call.py
"""

import ast
import json
import operator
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

client = OpenAI(api_key=api_key, base_url=base_url)

# ---------------- 工具实现 ----------------

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("指数过大")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("不支持的表达式")


def calculator(expression: str) -> str:
    """安全地计算数学表达式。"""
    if not isinstance(expression, str):
        return "错误：expression 必须是字符串"
    expression = expression.strip()
    if len(expression) > 200:
        return "错误：表达式太长"
    try:
        value = _eval_node(ast.parse(expression, mode="eval"))
    except ZeroDivisionError:
        return "错误：除数不能为 0"
    except Exception as exc:
        return f"计算失败：{exc}"
    if isinstance(value, float):
        value = round(value, 10)
        if value.is_integer():
            value = int(value)
    return str(value)


# ---------------- 工具描述 ----------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算数学表达式，支持 + - * / ** % 和括号。"
                           "当用户需要精确计算时使用，不要心算。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "要计算的表达式，例如 (12+8)*3",
                    }
                },
                "required": ["expression"],
            },
        },
    }
]

TOOL_FUNCS = {"calculator": calculator}


def main() -> None:
    messages = [
        {
            "role": "system",
            "content": "你可以使用计算器工具。需要计算时必须调用工具，不要心算。",
        },
        {
            "role": "user",
            "content": "帮我算一下 128 乘以 37 再减去 56 等于多少？",
        },
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0,
    )

    msg = response.choices[0].message
    print("模型第一轮文本：", msg.content)
    print("工具调用：", msg.tool_calls)

    if not msg.tool_calls:
        print("模型没有调用工具，直接回答：", msg.content)
        return

    messages.append(
        {
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [tc.model_dump() for tc in msg.tool_calls],
        }
    )

    for tc in msg.tool_calls:
        name = tc.function.name
        args: dict = {}

        try:
            args = json.loads(tc.function.arguments or "{}")
        except json.JSONDecodeError as exc:
            result = f"错误：参数不是合法 JSON（{exc}）"
        else:
            func = TOOL_FUNCS.get(name)
            if func is None:
                result = f"错误：未知工具 {name}"
            else:
                try:
                    result = func(**args)
                except Exception as exc:
                    result = f"工具执行失败：{exc}"

        print(f"执行工具 {name}，参数 {args}，结果 {result}")

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc.id,
                "content": str(result),
            }
        )

    final = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        temperature=0,
    )
    print("最终回答：", final.choices[0].message.content)


if __name__ == "__main__":
    main()
