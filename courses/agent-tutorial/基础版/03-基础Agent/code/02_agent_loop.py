"""完整 Agent 循环：模型自主决定调用工具，直到给出最终回答。

运行：python3 03-基础Agent/code/02_agent_loop.py
"""

import ast
import json
import operator
import os
import sys
from datetime import datetime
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
MAX_STEPS = 6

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


def current_time() -> str:
    now = datetime.now()
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    return f"{now:%Y-%m-%d %H:%M:%S} 星期{weekdays[now.weekday()]}"


# ---------------- 工具描述 ----------------

TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算数学表达式，支持 + - * / ** % 和括号。"
                           "需要精确计算时使用，不要心算。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "要计算的表达式，例如 (25+15)*3",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "获取当前日期、时间和星期。"
                           "当用户询问现在几点、今天几号时使用。",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
]

TOOL_FUNCS = {
    "calculator": calculator,
    "current_time": current_time,
}

SYSTEM_PROMPT = """你是一个会使用工具的助手。

规则：
1. 需要精确计算时，必须调用 calculator，不要心算。
2. 需要知道当前时间时，调用 current_time。
3. 工具返回错误时，根据错误信息调整；不要编造工具结果。
4. 回答用中文，简洁明了。"""

# ---------------- Agent 循环 ----------------


def run_agent(user_input: str) -> str | None:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    for step in range(1, MAX_STEPS + 1):
        print(f"\n===== 第 {step} 轮：请求模型 =====")

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOL_SPECS,
            tool_choice="auto",
            temperature=0.2,
        )

        msg = response.choices[0].message

        # 情况 1：模型不再调用工具，任务结束
        if not msg.tool_calls:
            content = msg.content or ""
            messages.append({"role": "assistant", "content": content})
            print("助手：", content)
            return content

        # 情况 2：模型要求调用工具
        # 先把 assistant 的工具调用意图加入历史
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

            # 解析参数
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError as exc:
                result = f"参数不是合法 JSON：{exc}"
            else:
                func = TOOL_FUNCS.get(name)
                if func is None:
                    result = f"未知工具：{name}"
                else:
                    try:
                        result = func(**args)
                    except TypeError as exc:
                        result = f"参数错误：{exc}"
                    except Exception as exc:
                        result = f"工具执行失败：{exc}"

            print(f"🔧 调用工具：{name}")
            print(f"   参数：{args}")
            print(f"   结果：{result}")

            # 把工具结果加入历史，注意 tool_call_id 要对应
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(result),
                }
            )

    print("\n⚠️ 达到最大轮数，停止。")
    return None


def main() -> None:
    question = "现在几点？另外 (25+15)*3 等于多少？"
    print("用户：", question)
    run_agent(question)


if __name__ == "__main__":
    main()
