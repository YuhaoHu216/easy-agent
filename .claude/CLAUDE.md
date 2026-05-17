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
├── app.py                    # 入口文件（~20行）：仅负责启动
├── config.py                 # 配置管理：环境变量统一读取
├── prompts.py                # 系统提示词模块
├── llm_client.py             # LLM 客户端封装（OpenAI 兼容接口）
├── css.py                    # CSS 样式（川农绿色主题）
├── ui.py                     # Gradio UI 构建 + 聊天逻辑 + 事件绑定
├── tool_registry.py          # 工具注册中心（核心扩展点）
├── requirements.txt          # Python 依赖
├── .env                      # 环境变量（API_URL, API_KEY, MODEL_NAME）
├── .env.example              # 环境变量模板
├── .gitignore
├── tools/
│   ├── __init__.py
│   ├── base_tool.py          # 工具抽象基类（BaseTool + ToolResult）
│   ├── weather_tool.py       # 天气查询工具
│   └── image_tool.py         # 随机图片工具
└── .claude/
    ├── settings.json
    ├── settings.local.json
    ├── CLAUDE.md
    └── skills/
        └── ui-ux-pro-max/
```

## 核心架构

### 请求流程

```
用户发送消息
  → ToolRegistry.detect_and_execute() 遍历所有已注册工具
  → 每个工具独立检测意图 + 执行 + 格式化结果
  → 构建 OpenAI 消息格式（system prompt + 工具结果 + 对话历史）
  → LLM 流式返回
  → Gradio Chatbot UI 实时更新
```

### 各模块职责

| 模块 | 职责 |
|------|------|
| `app.py` | 启动入口，调用 `build_ui()` + `launch()` |
| `config.py` | 从 `.env` 读取所有配置项，提供统一访问 |
| `prompts.py` | 系统提示词，后续可扩展多角色/多语言 |
| `llm_client.py` | OpenAI 兼容客户端 + 流式响应生成器 |
| `css.py` | 川农绿色主题 CSS 样式字符串 |
| `ui.py` | Gradio Blocks UI 构建 + `on_send`/`on_retry` + 事件绑定 |
| `tool_registry.py` | 工具注册中心，管理所有工具的生命周期 |
| `tools/base_tool.py` | 工具抽象基类，定义 `detect_intent`/`execute`/`format_for_llm` 接口 |
| `tools/weather_tool.py` | 天气工具（WeatherTool 类 + 底层函数） |
| `tools/image_tool.py` | 图片工具（ImageTool 类 + 底层函数） |

### 工具注册中心（核心扩展点）

`on_send` / `on_retry` 不再硬编码 if-else 判断具体工具，改为调用 `ToolRegistry.detect_and_execute(message)`。

**添加新工具的步骤：**
1. 在 `tools/` 下新建 `xxx_tool.py`
2. 继承 `BaseTool`，实现 `detect_intent()`、`execute()`、`format_for_llm()`
3. 在 `tool_registry.py` 的 `_register_all()` 中加一行 `ToolRegistry.register(XxxTool())`

无需修改 `ui.py`、`on_send`、`on_retry` 等任何核心逻辑。

### 状态管理

使用 Gradio 内置 `gr.State()`：
- `chat_history` (list): OpenAI 消息格式的对话历史
- `tool_status_state` (dict): 工具调用结果（展示在 UI 状态栏）

## 运行方式

```bash
pip install -r requirements.txt
cp .env.example .env  # 编辑 .env 填入 API_KEY
python app.py         # 启动在 127.0.0.1:8080
```

## 注意事项

- 这不是一个 Node.js 前端项目，没有 package.json / vite / tsconfig / 路由 / 组件化
- UI 由 Gradio 声明式 API 构建，所有前后端逻辑在同一个 Python 进程中
- `.env` 包含真实 API Key，已加入 `.gitignore`，不要提交到 Git
- 并发限制：最大 10 并发，队列最大 50（可在 `config.py` 调整）
- 当你对项目有修改后请更新这个文档
