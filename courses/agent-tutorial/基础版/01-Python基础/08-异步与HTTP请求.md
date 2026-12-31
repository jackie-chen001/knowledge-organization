# 第 8 章 异步与 HTTP 请求

> 本章目标：理解异步的基本概念，会用 `requests` 调用 HTTP 接口。下一模块用 OpenAI SDK 调用大模型；本节学的请求/响应、超时、状态码，用来理解 SDK 底下发生了什么。
> 预计时间：2 小时

---

## 8.1 同步 vs 异步

**同步**：一件事做完再做下一件。

```python
import time

def task(name, seconds):
    print(f"{name} 开始")
    time.sleep(seconds)
    print(f"{name} 结束")

task("烧水", 2)
task("切菜", 1)
```

总耗时约 3 秒。等水烧开的时候，什么也做不了。

**异步**：等待的时候去做别的事。

```python
import asyncio

async def task(name, seconds):
    print(f"{name} 开始")
    await asyncio.sleep(seconds)
    print(f"{name} 结束")

async def main():
    await asyncio.gather(
        task("烧水", 2),
        task("切菜", 1),
    )

asyncio.run(main())
```

总耗时约 2 秒。两个任务交替等待。

> 异步不会让单个任务变快，而是让「等待网络/磁盘」的时间被利用起来。Web 服务大量使用异步。

---

## 8.2 async / await 基本写法

```python
import asyncio

async def fetch_data():
    print("开始请求")
    await asyncio.sleep(1)   # 模拟网络等待
    print("请求完成")
    return {"data": 123}

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

规则：

- `async def` 定义异步函数（协程）
- 调用异步函数不会立刻执行，要用 `await` 等待
- `await` 只能写在 `async def` 里面
- 程序入口用 `asyncio.run(协程())`

初学者常见的错误：

```python
async def foo():
    return 1

result = foo()        # 错误：得到的是一个协程对象，不是 1
result = asyncio.run(foo())   # 正确
```

---

## 8.3 并发执行多个任务

```python
import asyncio

async def download(name, seconds):
    print(f"下载 {name} 开始")
    await asyncio.sleep(seconds)
    print(f"下载 {name} 完成")
    return f"{name} 的内容"

async def main():
    results = await asyncio.gather(
        download("文件A", 2),
        download("文件B", 1),
        download("文件C", 3),
    )
    print(results)

asyncio.run(main())
```

总耗时约 3 秒，而不是 6 秒。

> 本课程的项目后端用 FastAPI，它本身就是异步框架。不过为了降低理解难度，项目里的 Agent 循环先用同步写法，FastAPI 会自动用线程池处理，不影响使用。

---

## 8.4 HTTP 基础

调用大模型 API，本质就是发一个 HTTP 请求。

一个 HTTP 请求包含：

- **方法**：GET（获取）、POST（提交）、PUT、DELETE
- **URL**：接口地址
- **请求头 Headers**：身份认证、内容类型
- **请求体 Body**：提交的数据，通常是 JSON
- **响应**：状态码 + 响应体

常见状态码：

| 状态码 | 含义 |
| --- | --- |
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证，Key 不对 |
| 403 | 无权限 |
| 404 | 地址或资源不存在 |
| 429 | 请求太频繁，被限流 |
| 500 | 服务器内部错误 |

---

## 8.5 用 requests 发请求

先安装：

```bash
pip install requests
```

### GET 请求

```python
import requests

url = "https://api.github.com/repos/openai/openai-python"

response = requests.get(url, timeout=10)

print(response.status_code)   # 200
data = response.json()        # 把响应体解析成字典
print(data["full_name"])
print(data["stargazers_count"])
```

### 带请求头

很多接口需要认证：

```python
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
}
response = requests.get(url, headers=headers, timeout=10)
```

### POST 请求发送 JSON

```python
import requests

url = "https://httpbin.org/post"
payload = {"message": "hello", "count": 3}

response = requests.post(
    url,
    json=payload,          # 自动设置 Content-Type: application/json
    timeout=10,
)

print(response.status_code)
print(response.json())
```

> 如果接口在别的网络环境访问不了，可以换任意公开 API 练习，重点是掌握「发请求 → 看状态码 → 解析 JSON」这套流程。

### 错误处理

```python
import requests

try:
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()   # 4xx/5xx 时抛异常
    data = response.json()
except requests.Timeout:
    print("请求超时")
except requests.HTTPError as e:
    print(f"HTTP 错误：{e}")
    print(f"响应内容：{response.text}")
except requests.RequestException as e:
    print(f"请求失败：{e}")
```

要点：

- **一定要设置 `timeout`**，否则网络卡住时程序会一直等
- 先看 `status_code`，再看响应内容
- API 返回的错误信息通常在 `response.text` 里，排错时打印出来

---

## 8.6 一次完整的 API 调用长什么样

以调用大模型为例（下一模块会详细讲）：

```python
import requests

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": "Bearer sk-你的密钥",
    "Content-Type": "application/json",
}
payload = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "user", "content": "你好"}
    ],
}

response = requests.post(url, headers=headers, json=payload, timeout=60)
print(response.status_code)
print(response.json())
```

理解了这个，你就理解了「调用大模型」的底层。后面用 SDK 只是把它封装得更方便。

---

## 练习

### 练习 1：异步计时

写两个异步任务，分别等待 2 秒和 1 秒，用 `asyncio.gather` 并发执行，记录总耗时（提示：`time.time()`），验证总耗时接近 2 秒而不是 3 秒。

### 练习 2：调用公开 API

用 `requests.get` 调用 `https://api.github.com/users/torvalds`，打印：

- 状态码
- 用户名
- 关注者数量

加上 `timeout` 和 `raise_for_status()`。

### 练习 3：处理错误

故意把 URL 改成不存在的地址，观察报错，然后用 `try/except` 捕获并打印友好提示。

### 练习 4：封装请求函数

写函数 `get_json(url, headers=None)`：

- 发 GET 请求
- 成功返回解析后的字典
- 失败返回 `None` 并打印错误原因

---

## 本章小结

- 异步让等待时间被利用起来，`async def` + `await` + `asyncio.run`
- `asyncio.gather` 并发执行多个任务
- HTTP 请求 = 方法 + URL + 请求头 + 请求体
- 用 `requests` 发请求，记得 `timeout` 和 `raise_for_status()`
- 先看状态码，再看 JSON 内容
- 调用大模型 API 就是一次带认证头的 POST 请求

Python 基础到此结束。接下来进入 [大模型 LLM 基础](../02-LLM基础/README.md)。
