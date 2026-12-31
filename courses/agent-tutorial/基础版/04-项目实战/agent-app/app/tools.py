"""工具实现与注册。

新增工具的步骤：
1. 写一个函数，参数简单、返回字符串
2. 在 TOOL_SPECS 里加 schema
3. 在 TOOL_FUNCS 里注册
"""

import ast
import operator
import re
from datetime import datetime

from .config import KNOWLEDGE_DIR

# ---------------------------------------------------------------- 计算器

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
    """安全地计算数学表达式。"""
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


# ---------------------------------------------------------------- 当前时间


def current_time() -> str:
    now = datetime.now()
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    return f"{now:%Y-%m-%d %H:%M:%S} 星期{weekdays[now.weekday()]}"


# ---------------------------------------------------------------- 知识库检索

_chunks_cache: list[dict] | None = None


def _terms(text: str) -> set[str]:
    """提取英文词、数字、中文单字和二字组合，用于关键词匹配。"""
    text = text.lower()
    result = set(re.findall(r"[a-z0-9]+", text))
    chinese = re.findall(r"[一-鿿]", text)
    result.update(chinese)
    for i in range(len(chinese) - 1):
        result.add(chinese[i] + chinese[i + 1])
    return result


def _load_chunks() -> list[dict]:
    global _chunks_cache
    if _chunks_cache is not None:
        return _chunks_cache

    chunks: list[dict] = []
    if KNOWLEDGE_DIR.exists():
        for path in sorted(KNOWLEDGE_DIR.rglob("*")):
            if path.suffix.lower() not in {".md", ".txt"}:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            for block in re.split(r"\n\s*\n", text):
                block = block.strip()
                if len(block) >= 20:
                    chunks.append({"source": path.name, "text": block})

    _chunks_cache = chunks
    return chunks


def search_knowledge(query: str) -> str:
    """在公司知识库中做关键词检索，返回最相关的 3 段。"""
    chunks = _load_chunks()
    if not chunks:
        return "知识库为空，请先在 data/knowledge/ 目录放入 .md 或 .txt 文档。"

    query_terms = _terms(query)
    scored: list[tuple[int, dict]] = []
    for chunk in chunks:
        overlap = len(query_terms & _terms(chunk["text"]))
        if overlap > 0:
            scored.append((overlap, chunk))

    if not scored:
        return "未找到相关资料。"

    scored.sort(key=lambda item: item[0], reverse=True)
    top = [chunk for _, chunk in scored[:3]]
    return "\n\n".join(
        f"[来源：{chunk['source']}]\n{chunk['text']}" for chunk in top
    )


# ---------------------------------------------------------------- 工具注册

TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": (
                "查询公司内部知识库，包含产品介绍、报销差旅制度、常见问题等。"
                "当用户询问公司制度、产品信息、流程时使用。"
                "返回相关段落和来源文件名。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "要查询的问题或关键词",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": (
                "计算数学表达式，支持 + - * / ** % 和括号。"
                "涉及金额、数量、折扣等精确计算时使用，不要心算。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "要计算的表达式，例如 600*3*2",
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
            "description": "获取当前日期、时间和星期。用户询问现在几点、今天几号时使用。",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
]

TOOL_FUNCS = {
    "search_knowledge": search_knowledge,
    "calculator": calculator,
    "current_time": current_time,
}


def execute_tool(name: str, args: dict) -> str:
    """执行工具，所有异常都转成可读字符串返回给模型。"""
    func = TOOL_FUNCS.get(name)
    if func is None:
        return f"未知工具：{name}"

    if not isinstance(args, dict):
        return "参数必须是 JSON 对象"

    try:
        result = func(**args)
    except TypeError as exc:
        return f"参数错误：{exc}"
    except Exception as exc:
        return f"工具执行失败：{exc}"

    return str(result)
