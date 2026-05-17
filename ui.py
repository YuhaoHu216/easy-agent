"""Gradio UI 构建模块 — 界面布局、事件绑定、聊天逻辑"""

from __future__ import annotations

import uuid
import gradio as gr
from typing import Generator

from prompts import SYSTEM_PROMPT
from llm_client import stream_chat_response
from css import CUSTOM_CSS
from config import API_KEY, CONCURRENCY_LIMIT, QUEUE_MAX_SIZE
from tool_registry import ToolRegistry, ToolResult


# ── 会话管理 ──────────────────────────────────────────────

def new_chat_id() -> str:
    """生成 8 位短 ID"""
    return str(uuid.uuid4())[:8]


# ── 工具调度 ──────────────────────────────────────────────

def _run_tools(message: str) -> tuple[list[ToolResult], dict]:
    """运行所有匹配的工具，返回执行结果和用于UI展示的状态信息"""
    results = ToolRegistry.detect_and_execute(message)
    tool_status = {}
    if results:
        r = results[-1]
        tool_status = {"name": r.name, "status": r.status}
        if r.data and "city" in r.data:
            tool_status["city"] = r.data["city"]
    return results, tool_status


def _build_messages(history: list, tool_results: list[ToolResult]) -> list[dict]:
    """构建发送给 LLM 的完整消息列表"""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for r in tool_results:
        if r.success and r.context:
            messages.append({
                "role": "system",
                "content": f"[工具调用结果] {r.name}工具返回以下数据，请基于此回答用户问题：\n\n{r.context}"
            })
    for msg in history:
        messages.append(msg)
    return messages


# ── 格式转换 ──────────────────────────────────────────────

def format_chatbot(history: list) -> list:
    """将 OpenAI 格式消息列表转为 Gradio Chatbot 格式"""
    chatbot = []
    for msg in history:
        if msg["role"] == "user":
            chatbot.append([msg["content"], None])
        elif msg["role"] == "assistant":
            if chatbot and chatbot[-1][1] is None:
                chatbot[-1][1] = msg["content"]
            else:
                chatbot.append([None, msg["content"]])
    return chatbot


def format_tool_status(status: dict) -> str:
    """格式化工具调用状态为 HTML"""
    if not status or not status.get("name"):
        return ""
    name = status["name"]
    city = status.get("city", "")
    s = status.get("status", "")
    return f"""<div class="tool-status">🔧 调用 {name} 工具{city + ' ' if city else ''}— {s}</div>"""


# ── 核心聊天逻辑 ──────────────────────────────────────────

def on_send(message: str, history: list, tool_status: dict) -> Generator:
    """处理用户发送消息，流式返回回复"""
    if not message.strip():
        yield history, tool_status
        return

    results, tool_status = _run_tools(message)
    history.append({"role": "user", "content": message})

    api_messages = _build_messages(history, results)

    history.append({"role": "assistant", "content": ""})
    yield history, tool_status

    full_reply = ""
    for token in stream_chat_response(api_messages):
        full_reply += token
        history[-1] = {"role": "assistant", "content": full_reply}
        yield history, tool_status


def on_retry(history: list, tool_status: dict) -> Generator:
    """重试最后一条消息"""
    if not history:
        return history, tool_status

    last_user_msg = None
    for msg in reversed(history):
        if msg["role"] == "user":
            last_user_msg = msg["content"]
            break

    if last_user_msg is None:
        return history, tool_status

    if history and history[-1]["role"] == "assistant":
        history.pop()

    results, tool_status = _run_tools(last_user_msg)
    api_messages = _build_messages(history, results)

    history.append({"role": "assistant", "content": ""})
    yield history, tool_status

    full_reply = ""
    for token in stream_chat_response(api_messages):
        full_reply += token
        history[-1] = {"role": "assistant", "content": full_reply}
        yield history, tool_status


# ── UI 构建 ───────────────────────────────────────────────

def build_ui():
    theme = gr.themes.Soft(
        primary_hue="green",
        secondary_hue="green",
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Noto Sans SC"),
    )

    with gr.Blocks(
        css=CUSTOM_CSS,
        theme=theme,
        title="川小农 - 四川农业大学智能助手",
        fill_height=True,
    ) as demo:
        chat_history = gr.State([])
        tool_status_state = gr.State({})

        # ── 顶部标题栏 ──
        gr.HTML("""
        <div class="app-header">
            <div class="app-header-avatar">🌾</div>
            <div class="app-header-text">
                <h1>川小农</h1>
                <span>四川农业大学 · 专属校园智能助手</span>
            </div>
        </div>
        """)

        # ── API 配置检查 ──
        if not API_KEY or API_KEY == "sk-your-api-key-here":
            gr.HTML("""
            <div class="config-warning">
                ⚠️ 请在 <code>.env</code> 文件中填写正确的 <b>API_URL</b>、<b>API_KEY</b> 和 <b>MODEL_NAME</b> 后再使用。
            </div>
            """)

        # ── 工具调用状态 ──
        tool_status_html = gr.HTML("")

        # ── 聊天区域 ──
        chatbot = gr.Chatbot(
            value=[],
            label="",
            elem_classes=["chat-area"],
            height=520,
            show_label=False,
            bubble_full_width=False,
            avatar_images=(None, None),
            layout="bubble",
            sanitize_html=True,
        )

        # ── 输入区域 ──
        with gr.Row(elem_classes=["input-area"]):
            msg_input = gr.Textbox(
                placeholder="向川小农提问，了解四川农业大学的一切…",
                show_label=False,
                scale=1,
                container=False,
                lines=1,
                max_lines=6,
            )
            send_btn = gr.Button(
                "➤",
                elem_classes=["send-btn"],
                scale=0,
                min_width=40,
            )

        # ── 操作按钮 ──
        with gr.Row(elem_classes=["action-bar"]):
            clear_btn = gr.Button("🗑 清空对话", size="sm")
            retry_btn = gr.Button("↻ 重新生成", size="sm")

        # ── 示例问题 ──
        gr.Examples(
            examples=[
                "川农有几个校区？各有什么特点？",
                "川农的王牌专业有哪些？",
                "四川农业大学的食堂怎么样？",
                "新生入学需要准备什么？",
                "川农的奖学金政策是怎样的？",
                "学校的考研率如何？",
            ],
            inputs=msg_input,
            label="💡 试试这些问题",
        )

        # ── 事件绑定 ──

        def handle_send(message, history, tool_status):
            for new_history, new_tool_status in on_send(message, history, tool_status):
                yield (
                    format_chatbot(new_history),
                    new_history,
                    "",
                    format_tool_status(new_tool_status),
                    new_tool_status,
                )

        send_event = msg_input.submit(
            fn=handle_send,
            inputs=[msg_input, chat_history, tool_status_state],
            outputs=[chatbot, chat_history, msg_input, tool_status_html, tool_status_state],
        )
        send_event.then(lambda: None, js="() => document.querySelector('textarea').focus()")

        send_btn.click(
            fn=handle_send,
            inputs=[msg_input, chat_history, tool_status_state],
            outputs=[chatbot, chat_history, msg_input, tool_status_html, tool_status_state],
        ).then(lambda: None, js="() => document.querySelector('textarea').focus()")

        def handle_clear():
            return [], [], {}, ""

        clear_btn.click(
            fn=handle_clear,
            inputs=None,
            outputs=[chatbot, chat_history, tool_status_state, tool_status_html],
        )

        def handle_retry(history, tool_status):
            for new_history, new_tool_status in on_retry(history, tool_status):
                yield (
                    format_chatbot(new_history),
                    new_history,
                    format_tool_status(new_tool_status),
                    new_tool_status,
                )

        retry_btn.click(
            fn=handle_retry,
            inputs=[chat_history, tool_status_state],
            outputs=[chatbot, chat_history, tool_status_html, tool_status_state],
        )

    return demo
