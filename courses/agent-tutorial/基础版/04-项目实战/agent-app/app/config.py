"""项目配置：从 .env 读取，集中管理。"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat").strip()

# 设为 1 时不需要 API Key，用固定逻辑演示界面和工具调用
MOCK_MODE = os.getenv("MOCK_MODE", "0").strip() == "1"

# Agent 最大轮数，防止死循环
MAX_STEPS = int(os.getenv("MAX_STEPS", "6"))

KNOWLEDGE_DIR = BASE_DIR / "data" / "knowledge"
STATIC_DIR = BASE_DIR / "static"
