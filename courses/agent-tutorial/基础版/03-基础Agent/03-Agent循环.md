# 第 3 章 手写 Agent 循环

> 本章目标：不依赖任何 Agent 框架，从零写出一个完整的、可运行、可调试的 Agent。
> 预计时间：2 小时，本章是核心

---

## 3.1 循环的伪代码

```python
messages = [system, user]

for step in range(MAX_STEPS):
    response = 调用模型(messages, tools)

    if response 没有 tool_calls:
        把回答加入 messages
        return 回答

    把 assistant 的 tool_calls 加入 messages

    for call in response.tool_calls:
        结果 = 执行工具(call.name, call.arguments)
        把 tool 结果加入 messages

return "达到最大轮数"
```

就这么简单。难的是把每一步的异常和边界处理好。

---

## 3.2 完整代码

文件：`03-基础Agent/code/02_agent_loop.py`

```python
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
```

运行：

```bash
python3 03-基础Agent/code/02_agent_loop.py
```

---

## 3.3 逐段理解

### 消息历史

```python
messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_input},
]
```

整个循环共享这一份 `messages`。每一轮的工具调用和结果都会追加进去，模型才能「看到」之前发生了什么。

### 结束条件

```python
if not msg.tool_calls:
    return msg.content
```

模型不再要求调用工具，说明它认为可以回答了。这是最正常的结束方式。

### 为什么要有 MAX_STEPS

模型可能：

- 反复调用同一个工具
- 在工具报错后不断重试
- 陷入「再查一次」的循环

没有上限会浪费钱甚至死循环。一般设 5~10。

### 参数解析兜底

```python
try:
    args = json.loads(tc.function.arguments or "{}")
except json.JSONDecodeError:
    result = "参数不是合法 JSON"
```

模型偶尔会输出不完整的 JSON。不要让它导致整个程序崩溃。

### 未知工具

```python
func = TOOL_FUNCS.get(name)
if func is None:
    result = f"未知工具：{name}"
```

模型可能「幻觉」出一个不存在的工具。把错误告诉它，下一轮它通常会改用正确的。

### 工具异常

```python
try:
    result = func(**args)
except TypeError:
    result = "参数错误"
except Exception:
    result = "工具执行失败"
```

工具内部也可能出错（网络、文件不存在、除零）。错误信息要回填给模型，让它有机会调整。

### 工具结果转字符串

```python
"content": str(result)
```

协议要求 `content` 是字符串。

---

## 3.4 调试技巧

Agent 出问题时，最有效的方法是**打印完整的 messages**：

```python
import json
print(json.dumps(messages, ensure_ascii=False, indent=2, default=str))
```

重点检查：

1. `assistant` 消息的 `tool_calls` 和 `tool` 消息是否成对
2. `tool_call_id` 是否匹配
3. 工具结果是否为空
4. 是否有重复的历史消息
5. system prompt 是否被意外覆盖

### 常见失败模式

| 现象 | 可能原因 | 排查 |
| --- | --- | --- |
| 模型一直不调用工具 | 描述不清 / system 没强调 | 改工具描述 |
| 第二轮 400 | tool_calls 和 tool 消息不匹配 | 检查 id 和顺序 |
| 模型重复调用 | 工具结果没解决问题 | 改进结果内容或加提示 |
| 回答忽略工具结果 | 结果太长/太乱 | 精简结果，突出关键信息 |
| 越聊越慢 | 历史太长 | 裁剪历史或摘要 |

---

## 3.5 加工具的标准步骤

1. 写一个函数，参数尽量简单，返回字符串
2. 在 `TOOL_SPECS` 里加 JSON Schema
3. 在 `TOOL_FUNCS` 里注册函数
4. 在 system prompt 里说明什么时候用
5. 用 5 个以上问题测试，包括边界情况

---

## 练习

### 练习 1：加一个工具

加 `word_count(text)`：统计字符串的字符数。

要求：

- 描述清楚用途
- 参数是字符串
- 测试「'hello world' 有多少个字符？」

### 练习 2：加一个查询工具

用字典模拟一个员工表：

```python
EMPLOYEES = {
    "张三": {"department": "研发", "phone": "1234"},
    "李四": {"department": "市场", "phone": "5678"},
}
```

加工具 `find_employee(name)`，返回部门或「未找到」。

测试多轮问题：「张三在哪个部门？他的分机是多少？」

### 练习 3：让 Agent 失败

把 MAX_STEPS 改成 1，问一个需要两次工具调用的问题，观察结果。理解轮数限制的影响。

### 练习 4：打印完整历史

在每轮开始时打印 `messages` 的条数和最后一条的角色，观察循环的推进。

### 练习 5：改进错误处理

让 `calculator` 在收到非字符串参数时返回明确错误，测试模型能否自行修正。

---

## 本章小结

- Agent 循环 = 调模型 → 判断有无工具调用 → 执行 → 回填 → 继续
- 没有工具调用就是结束信号
- `MAX_STEPS` 防止死循环和成本失控
- 参数解析、未知工具、执行异常都要兜底
- 工具结果要以 `role="tool"` + `tool_call_id` 回填
- 调试时打印完整 messages，检查消息是否成对

## 章末自测

先不看答案，口头回答：

1. 模型返回 `tool_calls` 后，你的代码下一步做什么？
2. 为什么工具结果要带 `tool_call_id`？
3. 没有 `max_steps` 可能发生什么？
4. 工具报错时，为什么要把错误回填给模型？
5. 怎么判断 Agent 应该结束？

合格答案要点：

1. 解析参数、执行工具、把结果作为 `role="tool"` 回填，再调模型
2. 让模型知道这条结果对应哪次调用，消息才能配对
3. 死循环、重复调用、成本失控
4. 模型下一轮才有机会修正参数或换工具
5. 模型不再返回 `tool_calls`，或达到 `max_steps`

---

## 项目映射

这一章对应最终项目的：

- `04-项目实战/agent-app/app/agent.py` 的 `run_agent`
- `04-项目实战/agent-app/app/tools.py` 的 `execute_tool`

打开这两个文件，找到：

- 循环在哪里
- 工具结果在哪里回填
- `MAX_STEPS` 在哪里生效

---

## 离开本章前

- [ ] 能不看代码说出 Agent 循环的 5 个步骤
- [ ] 能新增一个工具并让它被调用
- [ ] 能解释 `MAX_STEPS` 和错误回填
- [ ] 能打印完整 messages 并检查配对
- [ ] 完成练习 1 和练习 2

---

下一章：[记忆与上下文管理](04-记忆与上下文.md)
