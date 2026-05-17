"""LLM 客户端模块 — 封装 OpenAI 兼容 API 调用"""

from __future__ import annotations

import httpx
from openai import OpenAI
from config import API_KEY, API_URL, MODEL_NAME

http_client = httpx.Client(trust_env=False)
client = OpenAI(
    api_key=API_KEY,
    base_url=API_URL,
    http_client=http_client,
)


def stream_chat_response(messages: list[dict], temperature: float = 0.7, max_tokens: int = 2048):
    """调用 LLM 流式返回"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
