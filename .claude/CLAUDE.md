# easy-agent-frontend

## 项目概述

**川小农** — 四川农业大学专属智能校园聊天助手。基于 Python + Gradio 构建的工具增强型 LLM 聊天应用。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 运行时 | Python 3 | 单一 Python 进程 |
| Web 框架 | Gradio >= 4.0.0 | 声明式 Blocks API 构建 UI |
| LLM SDK | OpenAI >= 1.0.0 | 调用 DeepSeek V4 Flash（兼容 OpenAI 接口） |
| 环境管理 | python-dotenv >= 1.0.0 | .env 加载 |
| 外部请求 | requests, bs4 | 工具模块中用于 API 调用和文档解析 |

## 目录结构

```
easy-agent-frontend/
├── app.py                    # 主应用入口（645行）：UI构建 + LLM调用 + 意图检测 + 事件绑定
├── requirements.txt          # Python 依赖
├── .env                      # 环境变量（API_URL, API_KEY, MODEL_NAME）
├── .env.example              # 环境变量模板
├── .gitignore
├── tools/
│   ├── __init__.py
│   ├── weather_tool.py       # 天气查询工具（意图检测 + API调用 + 结果格式化）
│   └── image_tool.py         # 随机图片工具（意图检测 + API调用 + 结果格式化）
└── .claude/
    ├── settings.json         # Claude Code 全局权限配置
    ├── settings.local.json   # Claude Code 本地权限配置
    ├── CLAUDE.md             # 本文件
    └── skills/
        └── ui-ux-pro-max/    # UI/UX 设计技能数据
```

## 核心架构

### 请求流程

```
用户发送消息
  → 意图检测（天气 / 图片关键词匹配）
  → 工具调用（如有需要，调用外部 API）
  → 构建 OpenAI 消息格式（system prompt + 工具结果 + 对话历史）
  → LLM 流式返回
  → Gradio Chatbot UI 实时更新
```

### app.py 核心函数

| 函数 | 作用 |
|------|------|
| `build_ui()` | 构建完整 Gradio UI（标题栏、聊天区、输入框、按钮） |
| `on_send(message, history, tool_status)` | 消息发送主逻辑 |
| `on_retry(history, tool_status)` | 重新生成最后一条回复 |
| `on_clear()` | 清空对话，生成新会话 ID |
| `new_chat()` | 生成 8 位 UUID 作为新会话 |
| `stream_chat_response(messages)` | 调用 OpenAI 兼容 API 流式聊天 |
| `format_chatbot(history)` | OpenAI 格式 → Gradio Chatbot 格式 |
| `format_tool_status(status)` | 工具调用状态 → HTML 展示 |

### 状态管理

使用 Gradio 内置 `gr.State()`：
- `chat_history` (list): OpenAI 消息格式的对话历史
- `tool_status_state` (dict): 工具调用结果（展示在 UI 状态栏）

### 系统提示词

角色定位为"川小农"，知识边界锁定在四川农业大学范围内，严格拒答非川农相关问题。针对新生/在校生/家长考生有不同回答策略。

### CSS 样式

全部手写在 Python 字符串中（app.py 第 234-492 行），川农绿色主题（主色 `#2d8c4a`），气泡式聊天气泡，无响应式断点。

## 运行方式

```bash
pip install -r requirements.txt
cp .env.example .env  # 编辑 .env 填入 API_KEY
python app.py         # 启动在 127.0.0.1:8080
```

## 工具模块

- **weather_tool.py**: 通过 27 个关键词检测天气意图，从 34 个常见城市名中提取城市，调用 `api.52vmy.cn` 天气 API
- **image_tool.py**: 通过 22 个关键词检测图片意图，调用 `api.52vmy.cn` 随机动漫图片 API

两个工具模块结构一致：`detect_*_intent()` → `query_*()` → `format_*_for_llm()` → 结果注入 LLM 上下文。

## 注意事项

- 这不是一个 Node.js 前端项目，没有 package.json / vite / tsconfig / 路由 / 组件化
- UI 由 Gradio 声明式 API 构建，所有前后端逻辑在同一个 Python 进程中
- `.env` 包含真实 API Key，已加入 `.gitignore`，不要提交到 Git
- 并发限制：最大 10 并发，队列最大 50
- 当你对项目有修改后请更新这个文档
