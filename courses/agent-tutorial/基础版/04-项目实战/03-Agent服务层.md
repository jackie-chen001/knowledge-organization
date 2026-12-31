# 第 3 章 Agent 服务层

> 本章目标：看懂模型调用、工具注册、Agent 循环是怎么组织的，并能新增工具。
> 预计时间：2 小时
> 说明：本章代码是**结构示意**，`...` 表示省略细节；完整可运行实现在 `agent-app/app/` 下，学习时对照源码看。

---

## 3.1 文件分工

```
config.py   配置
llm.py      调模型，产出事件
tools.py    工具函数 + schema + 执行器
agent.py    循环，串联模型和工具
main.py     HTTP 层
```

数据流：

```
main.py
  └── agent.run_agent(messages)
        ├── llm.stream_chat(messages, TOOL_SPECS)  → token / tool_calls
        └── tools.execute_tool(name, args)          → 字符串结果
```

---

## 3.2 配置：`config.py`

```python
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat").strip()
MOCK_MODE = os.getenv("MOCK_MODE", "0").strip() == "1"
MAX_STEPS = int(os.getenv("MAX_STEPS", "6"))
```

要点：

- `BASE_DIR` 是 `agent-app/`，不是 `app/`
- 所有配置集中在这里，其他文件只导入，不重复读环境变量
- `MOCK_MODE` 让项目在没 Key 时也能跑

---

## 3.3 模型调用：`llm.py`

对外只有一个生成器：

```python
def stream_chat(messages, tools):
    ...
    yield {"type": "token", "text": "..."}
    yield {"type": "tool_calls", "tool_calls": [...]}
```

### 真实模式

```python
stream = client.chat.completions.create(
    model=LLM_MODEL,
    messages=messages,
    tools=tools or [],
    tool_choice="auto" if tools else "none",
    temperature=0.3,
    stream=True,
)
```

### 累积工具调用

流式下，工具名和参数是分片到达的：

```python
tool_calls: dict[int, dict] = {}

for chunk in stream:
    delta = chunk.choices[0].delta

    if delta.content:
        yield {"type": "token", "text": delta.content}

    if delta.tool_calls:
        for tc in delta.tool_calls:
            slot = tool_calls.setdefault(tc.index, {"id": "", "name": "", "arguments": ""})
            if tc.id:
                slot["id"] = tc.id
            if tc.function:
                if tc.function.name:
                    slot["name"] = tc.function.name
                if tc.function.arguments:
                    slot["arguments"] += tc.function.arguments
```

关键：

- 用 `index` 区分多个并行工具调用
- `arguments` 必须 `+=` 拼接
- 流结束后再统一产出 `tool_calls` 事件

### 为什么先产出 token 再产出 tool_calls

模型可能先说一句「我先查一下资料」，然后才调用工具。文本要实时显示，工具调用要等参数拼完整才能执行。

### Mock 模式

```python
if MOCK_MODE:
    yield from _mock_stream(messages)
    return
```

Mock 用规则判断：

- 含算式 → 模拟调用 calculator
- 问时间 → 模拟调用 current_time
- 问公司信息 → 模拟调用 search_knowledge
- 工具结果回填后 → 返回一段演示文本

作用：

- 没有 Key 也能演示完整流程
- 前端开发不依赖模型
- 排查问题时可以排除模型因素

> Mock 不是「假项目」，而是开发时常用的隔离手段。

---

## 3.4 工具：`tools.py`

### 工具函数

```python
def calculator(expression: str) -> str: ...
def current_time() -> str: ...
def search_knowledge(query: str) -> str: ...
```

约定：

- 参数简单
- 返回字符串
- 不抛异常给上层（内部捕获，返回错误文本）

### 安全计算

不用 `eval()`，用 `ast` 只允许数字和基本运算：

```python
value = _eval_node(ast.parse(expression, mode="eval"))
```

限制：

- 只允许 `+ - * / ** %` 和括号
- 指数绝对值不超过 100
- 表达式长度不超过 200

> `eval("__import__('os').system('rm -rf /')")` 是真实风险。永远不要对模型输出直接 `eval`。

### 知识库检索

```python
def search_knowledge(query: str) -> str:
    chunks = _load_chunks()
    query_terms = _terms(query)
    ...
```

流程：

1. 读取 `data/knowledge/` 下的 `.md` / `.txt`
2. 按空行切块，过滤少于 20 字的块
3. 问题切词：英文词、数字、中文单字、中文二字组合
4. 计算重合度，取 Top 3
5. 拼成带来源的文本

缓存：

```python
_chunks_cache: list[dict] | None = None
```

第一次加载后缓存在内存，改文档要重启服务。

### 工具 Schema

```python
TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "...",
            "parameters": {...},
        },
    },
    ...
]
```

### 执行器

```python
def execute_tool(name: str, args: dict) -> str:
    func = TOOL_FUNCS.get(name)
    if func is None:
        return f"未知工具：{name}"
    try:
        return str(func(**args))
    except TypeError as exc:
        return f"参数错误：{exc}"
    except Exception as exc:
        return f"工具执行失败：{exc}"
```

所有错误都变成字符串回填给模型，让模型有机会修正。

---

## 3.5 Agent 循环：`agent.py`

```python
for step in range(1, MAX_STEPS + 1):
    content_parts = []
    tool_calls = []

    for event in stream_chat(messages, TOOL_SPECS):
        if event["type"] == "token":
            content_parts.append(event["text"])
            yield event
        elif event["type"] == "tool_calls":
            tool_calls = event["tool_calls"]

    content = "".join(content_parts)

    if not tool_calls:
        messages.append({"role": "assistant", "content": content})
        yield {"type": "done", "steps": step}
        return

    messages.append({
        "role": "assistant",
        "content": content,
        "tool_calls": [...],
    })

    for call in tool_calls:
        yield {"type": "tool_start", ...}
        result = ...
        yield {"type": "tool_result", ...}
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": str(result)})
```

### 事件协议

| 事件 | 谁消费 | 用途 |
| --- | --- | --- |
| `token` | 前端 | 追加文本 |
| `tool_start` | 前端 | 显示工具卡片 |
| `tool_result` | 前端 | 更新卡片结果 |
| `done` | 前端 | 结束光标 |
| `error` | 前端 | 显示错误 |

### 一个容易忽略的点

工具调用失败时，**也要把错误加入 messages**。否则下一轮模型不知道自己调用过工具，可能重复调用。

```python
messages.append({
    "role": "tool",
    "tool_call_id": call["id"],
    "content": str(result),   # result 可能是错误信息
})
```

---

## 3.6 新增一个工具

以「查询员工」为例。

### 第一步：写函数

```python
EMPLOYEES = {
    "张三": {"department": "研发部", "phone": "8001"},
    "李四": {"department": "市场部", "phone": "8002"},
}

def find_employee(name: str) -> str:
    info = EMPLOYEES.get(name)
    if info is None:
        return f"未找到员工：{name}。现有员工：{'、'.join(EMPLOYEES)}"
    return f"{name}：{info['department']}，分机 {info['phone']}"
```

### 第二步：加 schema

```python
{
    "type": "function",
    "function": {
        "name": "find_employee",
        "description": "按姓名查询员工的部门和分机号。用户询问同事联系方式时使用。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "员工姓名，例如 张三"}
            },
            "required": ["name"],
        },
    },
}
```

### 第三步：注册

```python
TOOL_FUNCS["find_employee"] = find_employee
```

### 第四步：更新 system prompt

在 `main.py` 的工具列表里加一句说明。

### 第五步：测试

- 「张三在哪个部门？」
- 「王五的分机是多少？」（不存在的员工）
- 「张三和李四分别在哪？」（可能触发两次调用）

---

## 练习

### 练习 1：加工具

按上面的步骤加 `find_employee`，用 Mock 模式之外的真实模型测试。

### 练习 2：改计算器

让计算器支持百分号写法，比如 `10%` 返回 `0.1`。注意不要破坏现有逻辑。

### 练习 3：改检索

把 Top 3 改成 Top 2，观察回答是否变差。再改成 Top 5，观察 Token 消耗。

### 练习 4：模拟工具报错

临时让 `search_knowledge` 抛异常，观察前端显示和模型下一轮的行为。

---

## 本章小结

- `config` 集中配置，`llm` 封装模型，`tools` 管工具，`agent` 管循环
- 流式下工具调用参数要累积拼接
- 工具返回统一是字符串，错误也回填
- Mock 模式让开发和演示不依赖真实模型
- 新增工具 = 函数 + schema + 注册 + 提示词 + 测试

下一章：[前端页面](04-前端页面.md)
