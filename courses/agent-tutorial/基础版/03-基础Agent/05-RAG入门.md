# 第 5 章 RAG 知识库入门

> 本章目标：让模型基于你自己的资料回答，而不是靠猜。
> 预计时间：2 小时

---

## 5.1 为什么需要 RAG

模型有三个硬伤：

1. 不知道你公司的内部制度、产品文档
2. 知识有截止日期
3. 不知道就会编（幻觉）

**RAG（Retrieval-Augmented Generation，检索增强生成）** 的思路：

> 先从你的资料里找出相关内容，再把内容放进 Prompt，让模型基于资料回答。

```
用户问题
   ↓
检索器：从知识库找出最相关的 3 段
   ↓
拼 Prompt：资料 + 问题 + 回答规则
   ↓
模型生成回答
```

模型不需要「记住」你的资料，只需要「读」你给它的片段。

---

## 5.2 RAG 的五个步骤

### 1. 加载（Load）

读取文档：Markdown、TXT、PDF、Word、网页、数据库。

课程项目先用 `.md` / `.txt`，最简单。

### 2. 切分（Chunk）

长文档要切成小段，因为：

- 整篇塞进 Prompt 太长、太贵
- 检索需要细粒度匹配

常见策略：

- 按标题/段落切
- 每段 300~800 字
- 相邻段落留一点重叠（overlap），避免语义被切断
- 保留来源信息（文件名、标题）

### 3. 索引（Index）

把每段变成可检索的形式：

- **关键词索引**：分词、倒排索引、BM25
- **向量索引**：用 embedding 模型把文本变成向量，按语义相似度检索

初学先用关键词，零依赖、可解释。

### 4. 检索（Retrieve）

根据用户问题，找出最相关的 Top-K 段。

### 5. 增强生成（Generate）

把检索结果放进 Prompt：

```
请只根据下面的资料回答问题。
如果资料中没有答案，回答「资料中未提及」，不要编造。

<资料>
[来源：报销制度.md]
...
[来源：差旅标准.md]
...
</资料>

<问题>
上海出差住宿标准是多少？
</问题>
```

---

## 5.3 关键词检索实现

中文没有空格，简单做法是用**单字 + 二字组合**作为特征。

例如「差旅标准」：

- 单字：差、旅、标、准
- 二字：差旅、旅标、标准

检索时计算问题和每个片段的特征重合度。

```python
import re


def terms(text: str) -> set[str]:
    text = text.lower()
    result = set(re.findall(r"[a-z0-9]+", text))   # 英文单词/数字
    chinese = re.findall(r"[一-鿿]", text)  # 中文字符

    result.update(chinese)
    for i in range(len(chinese) - 1):
        result.add(chinese[i] + chinese[i + 1])

    return result


def score(query: str, chunk: str) -> int:
    q = terms(query)
    c = terms(chunk)
    return len(q & c)
```

这个方案不完美，但：

- 零依赖
- 结果可解释
- 对课程演示足够

> 生产环境通常用 embedding + 向量库，或 BM25 + 向量混合检索，再加 rerank。

---

## 5.4 完整代码

文件：`03-基础Agent/code/03_rag.py`

```python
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

# 演示用的小型知识库
DOCUMENTS = {
    "差旅制度.md": """
上海、北京、深圳属于一线城市，住宿标准为每人每晚 600 元。
杭州、南京、成都等属于二线城市，住宿标准为每人每晚 450 元。
其他城市住宿标准为每人每晚 350 元。
出差补贴为每人每天 100 元，按实际出差天数计算。
""",
    "报销流程.md": """
员工出差结束后 7 个工作日内提交报销申请。
需要提供：发票原件、出差申请单、行程单。
单笔金额超过 5000 元需要部门负责人和财务总监双重审批。
报销款项通常在审批通过后 5 个工作日内到账。
""",
    "请假制度.md": """
年假：入职满一年享有 5 天，每满一年增加 1 天，最多 15 天。
病假：需提供医院证明，3 天以内由直属主管审批。
事假：按日扣薪，需提前 3 个工作日申请。
""",
}


def split_chunks(text: str) -> list[str]:
    """按空行切分，过滤太短的片段。"""
    blocks = re.split(r"\n\s*\n", text.strip())
    return [b.strip() for b in blocks if len(b.strip()) >= 20]


def terms(text: str) -> set[str]:
    text = text.lower()
    result = set(re.findall(r"[a-z0-9]+", text))
    chinese = re.findall(r"[一-鿿]", text)
    result.update(chinese)
    for i in range(len(chinese) - 1):
        result.add(chinese[i] + chinese[i + 1])
    return result


CHUNKS = [
    {"source": name, "text": chunk}
    for name, content in DOCUMENTS.items()
    for chunk in split_chunks(content)
]


def search(query: str, top_k: int = 3) -> list[dict]:
    q = terms(query)
    scored = []
    for chunk in CHUNKS:
        s = len(q & terms(chunk["text"]))
        if s > 0:
            scored.append((s, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]


def build_prompt(question: str, hits: list[dict]) -> str:
    if hits:
        context = "\n\n".join(
            f"[来源：{hit['source']}]\n{hit['text']}" for hit in hits
        )
    else:
        context = "（没有检索到相关资料）"

    return f"""请只根据下面的资料回答问题。
如果资料中没有答案，请回答「资料中未提及」，不要编造。

<资料>
{context}
</资料>

<问题>
{question}
</问题>
"""


def main() -> None:
    question = "3 个人去上海出差 2 晚，住宿大概要多少钱？"

    hits = search(question)
    print("检索到的片段：")
    for i, hit in enumerate(hits, 1):
        print(f"{i}. [{hit['source']}] {hit['text'][:60]}...")

    if not api_key:
        print("\n未配置 LLM_API_KEY，仅演示检索结果。")
        return

    client = OpenAI(api_key=api_key, base_url=base_url)
    prompt = build_prompt(question, hits)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你是一个严谨的公司制度助手。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    print("\n回答：")
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
```

运行：

```bash
python3 03-基础Agent/code/03_rag.py
```

预期回答：

```
3 个人去上海出差 2 晚，住宿费用大约为 600 × 3 × 2 = 3600 元（按 2 晚估算）。
```

模型会基于检索到的「上海住宿标准 600 元/人/晚」计算。注意：如果它算错了，可以再接一个 calculator 工具，或者先用工具算好再放进 Prompt。

---

## 5.5 RAG 的边界

RAG 不是万能的：

| 问题 | 说明 |
| --- | --- |
| 检索不到 | 资料里没有，或措辞差异太大 |
| 检索错了 | 关键词匹配到无关内容 |
| 切分不合理 | 答案被切在两段里 |
| 资料冲突 | 多个文档说法不一致 |
| 资料过时 | 需要版本管理 |
| 注入攻击 | 文档里藏着恶意指令 |

改进方向：

- 更好的切分：按标题层级、语义切分
- 向量检索：理解同义表达
- 混合检索：关键词 + 向量
- 重排（rerank）：用模型给候选片段打分
- 元数据过滤：按部门、时间、文档类型筛选
- 引用来源：回答里标注来自哪个文档
- 评测：准备「问题 → 期望答案」集合，定期测试召回率和准确率

---

## 5.6 RAG 与微调怎么选

| | RAG | 微调（Fine-tuning） |
| --- | --- | --- |
| 适合 | 知识频繁更新、需要引用来源 | 固定风格、特定任务格式 |
| 成本 | 低，改文档即可 | 高，要训练和部署 |
| 可解释 | 高，能看到引用的资料 | 低 |
| 新鲜度 | 实时 | 取决于训练数据 |

绝大多数「让模型懂公司知识」的需求，优先用 RAG。

---

## 练习

### 练习 1：换一个问题

用代码里的知识库问：

- 「病假需要什么材料？」
- 「报销超过 5000 元要找谁审批？」
- 「年假最多多少天？」

观察检索结果和回答。

### 练习 2：加一个文档

在 `DOCUMENTS` 里加一份「团建制度.md」，写 3~4 条规则，测试检索。

### 练习 3：问一个资料里没有的问题

问「公司股票代码是多少？」，确认模型回答「资料中未提及」。

### 练习 4：调整 top_k

把 `top_k` 改成 1 和 5，观察回答质量变化。

### 练习 5：改进切分

现在的切分按空行。试着改成按句子切分（句号、问号、感叹号），每 2~3 句一段，比较检索效果。

---

## 本章小结

- RAG = 先检索资料，再让模型基于资料回答
- 流程：加载 → 切分 → 索引 → 检索 → 增强生成
- 关键词检索简单可解释，适合入门
- Prompt 要明确「只根据资料回答，没有就说没有」
- RAG 有检索失败、切分不当、注入等风险
- 公司知识问答优先 RAG，不要急着微调

下一章：[多工具、规划与安全](06-多工具规划与安全.md)
