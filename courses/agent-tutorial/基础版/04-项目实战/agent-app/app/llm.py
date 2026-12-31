"""大模型调用封装：真实模型 + Mock 模式。

对外只暴露一个生成器 stream_chat(messages, tools)，
不断产出事件字典：
  {"type": "token", "text": "..."}                 文本增量
  {"type": "tool_calls", "tool_calls": [...]}      模型请求调用工具
"""

import json
import re
from typing import Generator

from openai import OpenAI

from .config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, MOCK_MODE

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not LLM_API_KEY:
            raise RuntimeError(
                "未配置 LLM_API_KEY。请在 agent-app/.env 中填入密钥，"
                "或设置 MOCK_MODE=1 使用演示模式。"
            )
        _client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    return _client


def stream_chat(
    messages: list[dict],
    tools: list[dict] | None = None,
) -> Generator[dict, None, None]:
    """流式调用模型，统一产出事件。"""
    if MOCK_MODE:
        yield from _mock_stream(messages)
        return

    client = _get_client()
    stream = client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
        tools=tools or [],
        tool_choice="auto" if tools else "none",
        temperature=0.3,
        stream=True,
    )

    # 工具调用是分片返回的，需要按 index 累积
    tool_calls: dict[int, dict] = {}

    for chunk in stream:
        if not chunk.choices:
            continue

        delta = chunk.choices[0].delta

        if delta.content:
            yield {"type": "token", "text": delta.content}

        if delta.tool_calls:
            for tc in delta.tool_calls:
                slot = tool_calls.setdefault(
                    tc.index,
                    {"id": "", "name": "", "arguments": ""},
                )
                if tc.id:
                    slot["id"] = tc.id
                if tc.function:
                    if tc.function.name:
                        slot["name"] = tc.function.name
                    if tc.function.arguments:
                        slot["arguments"] += tc.function.arguments

    if tool_calls:
        ordered = [tool_calls[i] for i in sorted(tool_calls)]
        # 有些服务商可能不返回 id，补一个占位，避免消息协议报错
        for i, call in enumerate(ordered):
            if not call["id"]:
                call["id"] = f"call_{i}"
        yield {"type": "tool_calls", "tool_calls": ordered}


def _mock_stream(messages: list[dict]) -> Generator[dict, None, None]:
    """演示模式：不调用真实模型，用规则模拟工具调用和回答。"""
    last = messages[-1] if messages else {"role": "user", "content": ""}

    if last.get("role") == "user":
        text = str(last.get("content", ""))

        # 含算式时模拟调用计算器
        match = re.search(r"[-+]?\d[\d\s.+\-*/()%]*", text)
        if match and any(op in match.group() for op in "+-*/%"):
            expression = match.group().strip()
            yield {
                "type": "tool_calls",
                "tool_calls": [
                    {
                        "id": "mock-calc",
                        "name": "calculator",
                        "arguments": json.dumps(
                            {"expression": expression}, ensure_ascii=False
                        ),
                    }
                ],
            }
            return

        # 问时间时模拟调用时间工具
        if any(k in text for k in ("几点", "时间", "日期", "星期")):
            yield {
                "type": "tool_calls",
                "tool_calls": [
                    {
                        "id": "mock-time",
                        "name": "current_time",
                        "arguments": "{}",
                    }
                ],
            }
            return

        # 涉及公司信息时模拟查询知识库
        if any(
            k in text
            for k in ("报销", "差旅", "住宿", "产品", "公司", "制度", "年假", "请假", "会议")
        ):
            yield {
                "type": "tool_calls",
                "tool_calls": [
                    {
                        "id": "mock-search",
                        "name": "search_knowledge",
                        "arguments": json.dumps({"query": text}, ensure_ascii=False),
                    }
                ],
            }
            return

        reply = (
            "（演示模式）我收到了你的问题。\n\n"
            "当前没有配置真实模型，所以我只能做简单的工具演示。"
            "在 agent-app/.env 中填入 LLM_API_KEY 并设置 MOCK_MODE=0，"
            "就能获得真实的模型回答。"
        )

    elif last.get("role") == "tool":
        result = str(last.get("content", ""))
        tool_call_id = str(last.get("tool_call_id", ""))

        # 找到最近一条用户消息，用于判断是否需要接着计算
        user_text = ""
        for m in reversed(messages[:-1]):
            if m.get("role") == "user":
                user_text = str(m.get("content", ""))
                break

        # Mock 状态机：检索到“每人每晚”价格后，如果用户问人数/晚数，再算一次
        if "mock-search" in tool_call_id and "每人每晚" in result:
            price_match = re.search(
                r"(\d+)\s*元\s*/\s*人\s*/\s*晚", result
            ) or re.search(r"每人每晚\s*(\d+)\s*元", result)
            people_match = re.search(r"(\d+)\s*(?:个人|人)", user_text)
            nights_match = re.search(r"(\d+)\s*(?:晚|天)", user_text)
            if price_match:
                price = int(price_match.group(1))
                people = int(people_match.group(1)) if people_match else 1
                nights = int(nights_match.group(1)) if nights_match else 1
                yield {
                    "type": "tool_calls",
                    "tool_calls": [
                        {
                            "id": "mock-calc-2",
                            "name": "calculator",
                            "arguments": json.dumps(
                                {"expression": f"{price}*{people}*{nights}"},
                                ensure_ascii=False,
                            ),
                        }
                    ],
                }
                return

        if "mock-calc" in tool_call_id:
            reply = f"（演示模式）计算完成，结果是 {result}。"
        else:
            reply = f"（演示模式）工具返回结果：\n\n{result[:800]}"

    else:
        reply = "（演示模式）请继续提问。"

    for char in reply:
        yield {"type": "token", "text": char}
