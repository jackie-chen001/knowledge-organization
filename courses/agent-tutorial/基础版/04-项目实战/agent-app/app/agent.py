"""Agent 循环：调用模型 → 执行工具 → 回填结果 → 继续。"""

import json
from typing import Generator

from .config import MAX_STEPS
from .llm import stream_chat
from .tools import TOOL_SPECS, execute_tool


def run_agent(messages: list[dict]) -> Generator[dict, None, None]:
    """运行 Agent，产出事件。messages 会被原地修改，保留完整对话。"""
    for step in range(1, MAX_STEPS + 1):
        content_parts: list[str] = []
        tool_calls: list[dict] = []

        for event in stream_chat(messages, TOOL_SPECS):
            if event["type"] == "token":
                content_parts.append(event["text"])
                yield event
            elif event["type"] == "tool_calls":
                tool_calls = event["tool_calls"]

        content = "".join(content_parts)

        # 没有工具调用，任务结束
        if not tool_calls:
            messages.append({"role": "assistant", "content": content})
            yield {"type": "done", "steps": step}
            return

        # 记录模型这次的工具调用意图
        messages.append(
            {
                "role": "assistant",
                "content": content,
                "tool_calls": [
                    {
                        "id": call["id"],
                        "type": "function",
                        "function": {
                            "name": call["name"],
                            "arguments": call["arguments"],
                        },
                    }
                    for call in tool_calls
                ],
            }
        )

        # 依次执行工具
        for call in tool_calls:
            name = call["name"]
            raw_args = call["arguments"]

            yield {"type": "tool_start", "name": name, "arguments": raw_args}

            args: dict = {}
            try:
                parsed = json.loads(raw_args or "{}")
            except json.JSONDecodeError as exc:
                result = f"参数不是合法 JSON：{exc}"
            else:
                if isinstance(parsed, dict):
                    args = parsed
                    result = execute_tool(name, args)
                else:
                    result = "参数必须是 JSON 对象"

            yield {"type": "tool_result", "name": name, "result": result}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": str(result),
                }
            )

    yield {"type": "done", "steps": MAX_STEPS, "note": "达到最大轮数"}
