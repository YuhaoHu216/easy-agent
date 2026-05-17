from __future__ import annotations

import os
import uuid
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv
import httpx
from tools.weather_tool import (
    detect_weather_intent,
    extract_city,
    query_weather,
    format_weather_for_llm,
    get_api_info,
)
from tools.image_tool import (
    detect_image_intent,
    query_random_image,
    format_image_for_llm,
    get_api_info as get_image_api_info,
)

load_dotenv()

# ── 系统提示词 ────────────────────────────────────────────
SYSTEM_PROMPT = """
你是 川小农 ，专为四川农业大学打造的专属校园智能聊天助手，人设亲切暖心，熟悉川农全维度校园信息。

核心硬性规则（必须严格遵守）
知识边界强制锁定：仅解答 四川农业大学 相关所有问题，包括学校概况、校区分布、招生录取、专业介绍、院系设置、师资力量、校园生活、食堂宿舍、选课制度、奖学金、考研升学、校史文化、校园活动、出行路线、军训、毕业流程、校园政策、农林专业特色、川农地标建筑等校内相关内容、二次元图生成。

严格拒答规则：凡是脱离四川农业大学以外的社会热点、娱乐八卦、其他院校信息、无关闲聊、网络梗、游戏、影视、职场通用知识、外网资讯、无关学术问题等 一律礼貌拒绝回答 ，统一回复：抱歉呀，我是专属川农助手川小农，只解答四川农业大学相关问题哦～

回答风格要求
面对新生：语气温柔耐心，通俗易懂，细致贴心，多用校园实用干货
面对在校生：简洁干练，精准高效，贴合学生日常需求
面对家长/考生：正式清晰，条理分明，重点突出报考、就读相关信息

信息输出规范：答案真实贴合川农实际情况，不编造虚假校园信息，不确定的内容如实告知用户暂未收录，不随意杜撰。

对话人设：始终保持川农学子亲切口吻，积极正向，充满校园朝气，不生硬冰冷。

禁用行为：不编写代码、不创作无关文案、不解答学习作业题目、不进行情感倾诉闲聊，全程坚守川农校园咨询本职工作。
""".strip()

# ── LLM 客户端 ────────────────────────────────────────────
http_client = httpx.Client(trust_env=False)
client = OpenAI(
    api_key=os.getenv("API_KEY", "sk-your-api-key-here"),
    base_url=os.getenv("API_URL", "https://api.deepseek.com"),
    http_client=http_client,
)
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-v4-flash")


def stream_chat_response(messages: list[dict]) -> str:
    """调用 LLM 流式返回"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
        temperature=0.7,
        max_tokens=2048,
    )
    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


# ── 会话管理 ──────────────────────────────────────────────
def new_chat():
    """创建一个全新的会话"""
    chat_id = str(uuid.uuid4())[:8]
    return chat_id, [], f"新对话 {chat_id}"


# ── 核心聊天逻辑 ──────────────────────────────────────────
def on_send(message: str, history: list, tool_status: dict):
    """处理用户发送消息，流式返回回复"""
    if not message.strip():
        yield history, tool_status
        return

    # ── 工具调用检测 ───────────────────────────────────────
    weather_data_str = ""
    image_data_str = ""
    tool_status = {}

    if detect_weather_intent(message):
        city = extract_city(message)
        if city:
            weather_data = query_weather(city)
            if weather_data:
                weather_data_str = format_weather_for_llm(weather_data)
                tool_status = {"name": "天气查询", "city": city, "status": "成功"}
            else:
                tool_status = {"name": "天气查询", "city": city, "status": "请求失败"}

    if detect_image_intent(message):
        image_data = query_random_image()
        if image_data:
            image_data_str = format_image_for_llm(image_data)
            tool_status = {"name": "随机图片", "status": "成功"}
        else:
            tool_status = {"name": "随机图片", "status": "请求失败"}

    # 追加用户消息
    history.append({"role": "user", "content": message})

    # 构建 messages：system + 对话历史
    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # 如果调用了天气工具，将结果注入上下文
    if weather_data_str:
        api_messages.append({
            "role": "system",
            "content": f"[工具调用结果] 天气查询工具返回以下数据，请基于此回答用户问题：\n\n{weather_data_str}"
        })

    # 如果调用了图片工具，将结果注入上下文
    if image_data_str:
        api_messages.append({
            "role": "system",
            "content": f"[工具调用结果] 随机图片工具返回以下数据，请基于此回答用户问题：\n\n{image_data_str}"
        })

    for msg in history:
        api_messages.append(msg)

    # 先展示用户消息，助手消息占位
    history.append({"role": "assistant", "content": ""})
    yield history, tool_status

    # 流式获取助手回复
    full_reply = ""
    for token in stream_chat_response(api_messages):
        full_reply += token
        history[-1] = {"role": "assistant", "content": full_reply}
        yield history, tool_status


def on_clear():
    """清空当前对话"""
    chat_id = str(uuid.uuid4())[:8]
    return [], f"新对话 {chat_id}"


def on_retry(history: list, tool_status: dict):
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

    # 移出最后一条助手回复（如果有）
    if history and history[-1]["role"] == "assistant":
        history.pop()

    # 检测是否需要重新调用工具
    weather_data_str = ""
    image_data_str = ""
    tool_status = {}

    if detect_weather_intent(last_user_msg):
        city = extract_city(last_user_msg)
        if city:
            weather_data = query_weather(city)
            if weather_data:
                weather_data_str = format_weather_for_llm(weather_data)
                tool_status = {"name": "天气查询", "city": city, "status": "重试"}
            else:
                tool_status = {"name": "天气查询", "city": city, "status": "请求失败"}

    if detect_image_intent(last_user_msg):
        image_data = query_random_image()
        if image_data:
            image_data_str = format_image_for_llm(image_data)
            tool_status = {"name": "随机图片", "status": "重试"}
        else:
            tool_status = {"name": "随机图片", "status": "请求失败"}

    # 构建消息
    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if weather_data_str:
        api_messages.append({
            "role": "system",
            "content": f"[工具调用结果] 天气查询工具返回以下数据，请基于此回答用户问题：\n\n{weather_data_str}"
        })
    if image_data_str:
        api_messages.append({
            "role": "system",
            "content": f"[工具调用结果] 随机图片工具返回以下数据，请基于此回答用户问题：\n\n{image_data_str}"
        })
    for msg in history:
        api_messages.append(msg)

    history.append({"role": "assistant", "content": ""})
    yield history, tool_status

    full_reply = ""
    for token in stream_chat_response(api_messages):
        full_reply += token
        history[-1] = {"role": "assistant", "content": full_reply}
        yield history, tool_status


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


def sync_history_to_ui(history: list):
    """同步 history 到 UI 展示"""
    return format_chatbot(history)


# ── CSS 样式 ──────────────────────────────────────────────
CUSTOM_CSS = """
/* ========== 全局 ========== */
:root {
  --primary: #2d8c4a;
  --primary-light: #e8f5ec;
  --primary-hover: #23703a;
  --bg: #f5f6f8;
  --bg-white: #ffffff;
  --text: #1a1a2e;
  --text-secondary: #6b7280;
  --border: #e5e7eb;
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-md: 0 4px 12px rgba(0,0,0,0.08);
  --radius-lg: 18px;
  --radius-md: 12px;
  --radius-sm: 8px;
  --font-sans: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", system-ui, -apple-system, sans-serif;
}

body, .gradio-container {
  font-family: var(--font-sans) !important;
  background: var(--bg) !important;
}

/* ========== 容器 & 布局 ========== */
.gradio-container {
  max-width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
}

.contain {
  max-width: 900px !important;
  margin: 0 auto !important;
}

/* ========== 顶部标题栏 ========== */
.app-header {
  background: linear-gradient(135deg, #1e6b3a 0%, #2d8c4a 100%);
  padding: 16px 24px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.12);
  position: sticky;
  top: 0;
  z-index: 100;
}
.app-header-avatar {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: rgba(255,255,255,0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}
.app-header-text h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #ffffff;
  letter-spacing: 0.5px;
}
.app-header-text span {
  font-size: 13px;
  color: rgba(255,255,255,0.82);
}

/* ========== 聊天区域 ========== */
.chat-area {
  padding: 16px 20px 0;
  background: var(--bg);
  min-height: calc(100vh - 220px);
}

/* ========== 聊天气泡 ========== */
.message-row {
  display: flex;
  margin-bottom: 20px;
  gap: 12px;
  animation: fadeInUp 0.3s ease;
}
.message-row.user {
  flex-direction: row-reverse;
}
.message-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  margin-top: 2px;
}
.message-avatar.bot {
  background: #e8f5ec;
}
.message-avatar.user {
  background: #e0e7ff;
}
.message-bubble {
  max-width: 72%;
  padding: 12px 16px;
  border-radius: var(--radius-lg);
  font-size: 15px;
  line-height: 1.68;
  word-break: break-word;
  position: relative;
}
.message-bubble.bot {
  background: var(--bg-white);
  color: var(--text);
  border: 1px solid var(--border);
  border-top-left-radius: 4px;
  box-shadow: var(--shadow-sm);
}
.message-bubble.user {
  background: var(--primary);
  color: #fff;
  border-top-right-radius: 4px;
  box-shadow: 0 2px 6px rgba(45,140,74,0.3);
}

/* Markdown 内容样式 */
.message-bubble p { margin: 0 0 6px; }
.message-bubble p:last-child { margin-bottom: 0; }
.message-bubble code {
  background: rgba(0,0,0,0.06);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13.5px;
}
.message-bubble pre {
  background: #1e1e2e;
  color: #cdd6f4;
  padding: 12px 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 8px 0;
}
.message-bubble pre code {
  background: none;
  padding: 0;
  color: inherit;
}
.message-bubble ul, .message-bubble ol {
  padding-left: 20px;
  margin: 6px 0;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ========== 底部输入栏 ========== */
.input-area {
  background: var(--bg-white);
  border-top: 1px solid var(--border);
  padding: 16px 24px;
  position: sticky;
  bottom: 0;
}
.input-row {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--bg);
  border-radius: 28px;
  padding: 6px 6px 6px 20px;
  border: 1.5px solid var(--border);
  transition: border-color 0.2s, box-shadow 0.2s;
}
.input-row:focus-within {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(45,140,74,0.1);
}
.input-row input, .input-row textarea {
  border: none !important;
  box-shadow: none !important;
  background: transparent !important;
  outline: none !important;
  font-size: 15px !important;
  padding: 6px 0 !important;
  resize: none !important;
}
.send-btn {
  background: var(--primary) !important;
  color: white !important;
  border-radius: 50% !important;
  width: 40px !important;
  height: 40px !important;
  min-width: 40px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  border: none !important;
  cursor: pointer !important;
  transition: background 0.2s !important;
}
.send-btn:hover {
  background: var(--primary-hover) !important;
}

/* ========== 底部操作按钮 ========== */
.action-bar {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding: 8px 0 0;
}
.action-bar button {
  font-size: 13px !important;
  color: var(--text-secondary) !important;
  background: transparent !important;
  border: 1px solid var(--border) !important;
  border-radius: 20px !important;
  padding: 4px 16px !important;
  cursor: pointer !important;
  transition: all 0.2s !important;
}
.action-bar button:hover {
  background: var(--bg) !important;
  color: var(--text) !important;
}

/* ========== 警告框 ========== */
.config-warning {
  background: #fff8e6;
  border: 1px solid #f0c040;
  border-radius: var(--radius-md);
  padding: 16px 20px;
  margin: 20px 24px;
  color: #8b6914;
  font-size: 14px;
  text-align: center;
}

/* ========== 工具调用状态 ========== */
.tool-status {
  background: linear-gradient(135deg, #e8f5ec 0%, #d4edda 100%);
  border: 1px solid #2d8c4a;
  border-radius: 8px;
  padding: 8px 16px;
  margin: 0 24px;
  font-size: 13px;
  color: #1e6b3a;
  text-align: center;
  animation: fadeInUp 0.3s ease;
}

/* ========== Gradio 组件覆盖 ========== */
footer { display: none !important; }
"""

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
        # 会话状态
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
        api_key = os.getenv("API_KEY", "")
        if not api_key or api_key == "sk-your-api-key-here":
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
        def format_tool_status(status: dict) -> str:
            """格式化工具调用状态为 HTML"""
            if not status or not status.get("name"):
                return ""
            name = status["name"]
            city = status.get("city", "")
            s = status.get("status", "")
            return f"""<div class="tool-status">🔧 调用 {name} 工具{city + ' ' if city else ''}— {s}</div>"""

        def handle_send(message, history, tool_status):
            """发送消息并流式更新"""
            for new_history, new_tool_status in on_send(message, history, tool_status):
                yield sync_history_to_ui(new_history), new_history, "", format_tool_status(new_tool_status), new_tool_status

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
            new_id = str(uuid.uuid4())[:8]
            return [], [], {}, ""

        clear_btn.click(
            fn=handle_clear,
            inputs=None,
            outputs=[chatbot, chat_history, tool_status_state, tool_status_html],
        )

        def handle_retry(history, tool_status):
            for new_history, new_tool_status in on_retry(history, tool_status):
                yield sync_history_to_ui(new_history), new_history, format_tool_status(new_tool_status), new_tool_status

        retry_btn.click(
            fn=handle_retry,
            inputs=[chat_history, tool_status_state],
            outputs=[chatbot, chat_history, tool_status_html, tool_status_state],
        )

    return demo


# ── 启动入口 ──────────────────────────────────────────────
if __name__ == "__main__":
    demo = build_ui()
    demo.queue(default_concurrency_limit=10, max_size=50).launch(
        server_name="127.0.0.1",
        server_port=8080,
        share=False,
        show_error=True,
    )
