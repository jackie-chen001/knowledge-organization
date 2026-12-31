"""RAG 入门：关键词检索 + 基于资料回答。

运行：python3 03-基础Agent/code/03_rag.py
未配置 API Key 时，只演示检索结果。
"""

import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

api_key = os.getenv("LLM_API_KEY", "").strip()
base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com").strip()
model = os.getenv("LLM_MODEL", "deepseek-chat").strip()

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
    return [block.strip() for block in blocks if len(block.strip()) >= 20]


def terms(text: str) -> set[str]:
    """提取英文词、数字、中文单字和中文二字组合。"""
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
    query_terms = terms(query)
    scored: list[tuple[int, dict]] = []

    for chunk in CHUNKS:
        overlap = len(query_terms & terms(chunk["text"]))
        if overlap > 0:
            scored.append((overlap, chunk))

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
    if not hits:
        print("（无）")
    for i, hit in enumerate(hits, 1):
        preview = hit["text"][:60].replace("\n", " ")
        print(f"{i}. [{hit['source']}] {preview}...")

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
