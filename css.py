"""CSS 样式模块 — 川农绿色主题"""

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
