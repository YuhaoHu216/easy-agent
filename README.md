# 川小农 — 四川农业大学智能校园助手

基于 Python + Gradio 构建的工具增强型 LLM 聊天应用，专为四川农业大学打造的专属校园智能问答助手。

## 功能特性

- **校园知识问答** — 覆盖川农全维度信息：校区分布、招生录取、专业介绍、校园生活、选课制度、考研升学等
- **天气查询** — 支持全国城市实时天气（温度、湿度、风力、空气质量、生活指数）
- **图片生成** — 随机高清动漫图片
- **流式对话** — LLM 实时流式返回，打字机效果
- **工具增强** — 本地意图识别 + 外部 API 调用，结果注入 LLM 上下文

## 快速开始

### 环境要求

- Python 3.8+

### 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API_KEY
```

### 运行

```bash
python app.py
```

启动后访问 `http://127.0.0.1:8080`

## 项目结构

```
easy-agent-frontend/
├── app.py                    # 主应用入口：UI 构建 + LLM 调用 + 意图检测
├── requirements.txt          # Python 依赖
├── .env.example              # 环境变量模板
├── .gitignore
└── tools/
    ├── weather_tool.py       # 天气查询工具
    └── image_tool.py         # 随机图片工具
```

## 架构说明

```
用户发送消息
  → 意图检测（天气 / 图片关键词匹配）
  → 工具调用（外部 API）
  → 构建 OpenAI 消息格式（system prompt + 工具结果 + 对话历史）
  → LLM 流式返回
  → Chatbot UI 实时更新
```

- **UI 框架**: Gradio Blocks API，声明式构建，自定义川农绿色主题 CSS
- **LLM 客户端**: OpenAI SDK，兼容 DeepSeek 等接口
- **状态管理**: Gradio `gr.State()` 管理对话历史和工具状态

## 配置说明

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `API_URL` | OpenAI 兼容接口地址 | `https://api.deepseek.com` |
| `API_KEY` | API 密钥 | - |
| `MODEL_NAME` | 模型名称 | `deepseek-v4-flash` |
