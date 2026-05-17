"""工具抽象基类 — 所有工具模块的基类。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ToolResult:
    """工具执行结果"""

    name: str                          # 工具名称（用于UI展示）
    success: bool                      # 调用是否成功
    context: str = ""                  # 注入 LLM 上下文的格式化文本
    status: str = ""                   # 状态描述
    data: Optional[dict] = None        # 原始返回数据


class BaseTool(ABC):
    """工具抽象基类"""

    # 子类必须定义
    name: str = ""
    description: str = ""

    @abstractmethod
    def detect_intent(self, message: str) -> bool:
        """检测用户消息是否触发该工具"""
        ...

    @abstractmethod
    def execute(self, message: str) -> ToolResult:
        """执行工具逻辑"""
        ...

    def format_for_llm(self, result: ToolResult) -> str:
        """将执行结果格式化为注入LLM上下文的文本，默认返回 context"""
        return result.context
