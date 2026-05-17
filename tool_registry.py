"""工具注册中心 — 管理所有工具的生命周期。"""

from __future__ import annotations

from tools.base_tool import BaseTool, ToolResult
from tools.weather_tool import WeatherTool
from tools.image_tool import ImageTool


class ToolRegistry:
    """工具注册中心（单例模式）"""

    _tools: list[BaseTool] = []
    _initialized = False

    @classmethod
    def register(cls, tool: BaseTool):
        """注册一个工具实例"""
        cls._tools.append(tool)

    @classmethod
    def detect_and_execute(cls, message: str) -> list[ToolResult]:
        """遍历所有已注册工具，检测意图并执行，返回结果列表"""
        cls._ensure_initialized()
        results = []
        for tool in cls._tools:
            if tool.detect_intent(message):
                result = tool.execute(message)
                results.append(result)
        return results

    @classmethod
    def get_all(cls) -> list[BaseTool]:
        """获取所有已注册工具"""
        cls._ensure_initialized()
        return list(cls._tools)

    @classmethod
    def _ensure_initialized(cls):
        """懒初始化：确保工具已注册"""
        if not cls._initialized:
            cls._initialized = True
            _register_all()


def _register_all():
    """注册所有工具 — 新增工具在这里加一行"""
    ToolRegistry.register(WeatherTool())
    ToolRegistry.register(ImageTool())
