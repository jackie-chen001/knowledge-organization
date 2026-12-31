# 第 3 章 第一次调用大模型 API

> 本章目标：写出并运行第一个调用大模型的 Python 程序，看懂返回结果。
> 预计时间：1.5 小时

---

## 3.1 为什么用「OpenAI 兼容协议」

OpenAI 的接口格式已经成为事实标准。国内主流服务商（DeepSeek、通义千问、Kimi、智谱等）都提供「OpenAI 兼容」接口。

这意味着：

- 同一套代码，改 `base_url` 和 `model` 就能换服务商
- 网上绝大多数教程和工具都适用
- 后面 Agent 的工具调用、流式输出，写法完全一致

---

## 3.2 安装 SDK

在课程根目录、虚拟环境已激活的情况下：

```bash
pip install openai python-dotenv
```

- `openai`：官方 Python SDK
- `python-dotenv`：从 `.env` 文件读取配置

---

## 3.3 准备配置

课程根目录应该有 `.env` 文件（从 `.env.example` 复制）：

```ini
LLM_API_KEY=sk-你的密钥
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
```

> 不要把这些值直接写进代码。代码可能被提交、分享，密钥会泄露。

---

## 3.4 完整代码

文件：`02-LLM基础/code/01_first_call.py`

```python
"""第一次调用大模型 API。"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# 读取课程根目录的 .env
ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

api_key = os.getenv("LLM_API_KEY", "").strip()
base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com").strip()
model = os.getenv("LLM_MODEL", "deepseek-chat").strip()

if not api_key:
    sys.exit("未找到 LLM_API_KEY，请先在课程根目录配置 .env 文件。")

# 创建客户端
client = OpenAI(api_key=api_key, base_url=base_url)

# 发起请求
response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "你是一个耐心的编程老师，回答尽量简短。"},
        {"role": "user", "content": "用一句话解释什么是大语言模型。"},
    ],
    temperature=0.7,
)

# 取出回答
answer = response.choices[0].message.content
print("模型回答：")
print(answer)

print("-" * 40)
if response.usage:
    print(
        f"Token 用量：输入 {response.usage.prompt_tokens}，"
        f"输出 {response.usage.completion_tokens}，"
        f"合计 {response.usage.total_tokens}"
    )
```

运行：

```bash
python3 02-LLM基础/code/01_first_call.py
```

预期输出类似：

```
模型回答：
大语言模型是一种通过海量文本训练、能够理解和生成自然语言的人工智能程序。
----------------------------------------
Token 用量：输入 31，输出 28，合计 59
```

> 具体数字会变，能看到“输入/输出/合计”三行即可。

---

## 3.5 逐行理解

### 读取 .env

```python
ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
```

- `__file__` 是当前脚本路径
- `.resolve()` 转成绝对路径
- `.parents[2]` 往上退三级：`code` → `02-LLM基础` → 课程根目录
- `load_dotenv()` 把 `.env` 里的键值对加载到环境变量

### 创建客户端

```python
client = OpenAI(api_key=api_key, base_url=base_url)
```

`base_url` 指向服务商的接口地址。SDK 会自动在末尾拼接 `/chat/completions`。

### 发起请求

```python
response = client.chat.completions.create(
    model=model,
    messages=[...],
    temperature=0.7,
)
```

必填参数：

- `model`：模型名称
- `messages`：对话消息列表

常用可选参数：

- `temperature`：随机性
- `max_tokens`：输出上限
- `stream`：是否流式（下一章）
- `tools`：可用工具（Agent 模块）

### 取回答

```python
response.choices[0].message.content
```

- `choices` 是候选回答列表，通常只有一个
- `[0]` 取第一个
- `.message.content` 是文本内容

---

## 3.6 返回结果的结构

把 `response` 打印出来，或转成字典看：

```python
print(response.model_dump_json(indent=2))
```

大致结构：

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1710000000,
  "model": "deepseek-chat",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "大语言模型是……"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 31,
    "completion_tokens": 28,
    "total_tokens": 59
  }
}
```

需要关注的字段：

| 字段 | 含义 |
| --- | --- |
| `choices[0].message.content` | 回答文本 |
| `choices[0].finish_reason` | 结束原因：`stop` 正常结束，`length` 达到 max_tokens 被截断 |
| `usage.prompt_tokens` | 输入 Token |
| `usage.completion_tokens` | 输出 Token |
| `usage.total_tokens` | 总计 |

---

## 3.7 常见错误与排查

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| `401 Unauthorized` | Key 错误、过期、带空格 | 检查 `.env`，重新生成 Key |
| `404 Not Found` | base_url 或 model 写错 | 对照服务商文档 |
| `429 Too Many Requests` | 请求过快或额度用尽 | 降低频率、检查余额 |
| `APIConnectionError` | 网络不通 | 检查网络/代理，换服务商 |
| `Timeout` | 网络慢或输出太长 | 增加 timeout，减少 max_tokens |
| 中文乱码 | 终端编码问题 | 一般不影响 API，写入文件时用 utf-8 |
| `content` 是 `None` | 模型触发了工具调用或拒答 | 检查 `tool_calls` 和 `finish_reason` |

### 调试技巧

把完整错误打印出来：

```python
from openai import APIError, APIConnectionError, RateLimitError

try:
    response = client.chat.completions.create(...)
except RateLimitError:
    print("限流或余额不足")
except APIConnectionError as e:
    print("网络连接失败：", e)
except APIError as e:
    print("API 错误：", e.status_code, e.message)
```

---

## 3.8 安全提醒

- **永远不要把 Key 写进代码**，用 `.env` 或环境变量
- `.env` 加入 `.gitignore`
- 不要把 Key 发到群里、截图里
- 怀疑泄露时立刻去平台删除并重新生成
- 公司项目建议用服务端代理，不要在前端直接调用模型 API

---

## 练习

### 练习 1：改一个问题

把代码里的问题改成「用三句话解释什么是 Agent」，运行看结果。

### 练习 2：改 system prompt

把 system 改成「你是一个只用文言文回答的学者」，观察输出变化。

### 练习 3：调整 temperature

分别用 `temperature=0` 和 `temperature=1.5` 问同一个问题各三次，比较输出差异。

### 练习 4：打印用量

修改代码，输出「本次共消耗 X 个 Token」。

### 练习 5：多轮对话

构造 `messages`，先让用户说「我叫小明」，助手回复，再问「我叫什么」，验证模型能答对。

---

## 本章小结

- 用 OpenAI SDK + 兼容接口调用任意主流模型
- 配置放在 `.env`，不要硬编码
- `messages` 是对话列表，`system` 设规则，`user` 提问
- 返回结果看 `choices[0].message.content` 和 `usage`
- 遇到错误先看状态码和错误信息
- Key 是密码，妥善保管

下一章：[Prompt 工程](04-Prompt工程.md)
