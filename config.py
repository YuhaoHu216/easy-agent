"""应用配置 — 集中管理所有环境变量和常量"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM 配置 ──
API_KEY = os.getenv("API_KEY", "sk-your-api-key-here")
API_URL = os.getenv("API_URL", "https://api.deepseek.com")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-v4-flash")

# ── 服务器配置 ──
SERVER_HOST = os.getenv("SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8080"))
SHARE = os.getenv("SHARE", "false").lower() == "true"

# ── 并发配置 ──
CONCURRENCY_LIMIT = int(os.getenv("CONCURRENCY_LIMIT", "10"))
QUEUE_MAX_SIZE = int(os.getenv("QUEUE_MAX_SIZE", "50"))
