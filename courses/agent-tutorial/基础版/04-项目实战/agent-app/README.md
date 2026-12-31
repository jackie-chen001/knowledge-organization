# 小云 · 公司知识助手

课程最终项目：一个可运行的 Agent Web 应用。

- FastAPI 后端
- 原生 HTML/CSS/JS 前端
- 流式输出（SSE）
- 工具调用：知识库检索、计算器、当前时间
- 会话记忆
- Mock 模式：没有 API Key 也能跑

---

## 快速开始

```bash
cd 04-项目实战/agent-app

# 1. 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置密钥
cp .env.example .env
# 编辑 .env，填入 LLM_API_KEY

# 4. 启动
uvicorn app.main:app --reload
```

打开 <http://127.0.0.1:8000>。

### 没有 API Key？

编辑 `.env`：

```ini
MOCK_MODE=1
```

再启动，界面和工具调用流程都能演示，只是回答是预设文本。

---

## 目录结构

```
agent-app/
├── app/
│   ├── config.py       配置读取
│   ├── llm.py          模型调用 + Mock
│   ├── tools.py        工具实现与注册
│   ├── agent.py        Agent 循环
│   └── main.py         FastAPI 入口
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── data/knowledge/     知识库文档
├── requirements.txt
├── .env.example
└── Dockerfile
```

---

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 聊天页面 |
| GET | `/api/health` | 健康检查 |
| POST | `/api/chat` | 流式聊天（SSE） |
| POST | `/api/reset` | 清空会话 |

### POST /api/chat

请求：

```json
{
  "session_id": "abc",
  "message": "上海出差住宿标准是多少？"
}
```

响应（SSE）：

```
data: {"type":"start"}

data: {"type":"tool_start","name":"search_knowledge","arguments":"{\"query\":\"...\"}"}

data: {"type":"tool_result","name":"search_knowledge","result":"[来源：...]"}

data: {"type":"token","text":"根"}

data: {"type":"done","steps":2}
```

---

## 常见问题

### 页面显示「后端未连接」

确认 uvicorn 已启动，端口是 8000，浏览器访问的是 `http://127.0.0.1:8000`。

### 回答报 401

`.env` 里的 `LLM_API_KEY` 不对，或带了引号/空格。

### 回答报 404

`LLM_BASE_URL` 或 `LLM_MODEL` 与服务商不匹配。

### 工具一直没被调用

检查 `MOCK_MODE` 是否为 0，模型是否支持工具调用，以及工具描述是否清楚。

### 修改知识库后没生效

知识库有内存缓存，重启服务即可。
