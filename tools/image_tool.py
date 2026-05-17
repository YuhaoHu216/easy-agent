"""
随机图片工具模块
调用维梦API获取随机高清动漫图片。
"""

import requests
from typing import Optional

from tools.base_tool import BaseTool, ToolResult

# ── 图片 API 配置 ────────────────────────────────────────────
IMAGE_API_URL = "https://api.52vmy.cn/api/img/tu/man"
IMAGE_DOC_URL = "https://api.52vmy.cn/doc/img/tu/man.html"

# ── 图片意图关键词 ──────────────────────────────────────────
IMAGE_KEYWORDS = [
    "来张图", "来张图片", "随机图片", "动漫图片", "二次元图片",
    "随机动漫", "动漫图", "二次元图", "来张动漫", "来张二次元",
    "美图", "图片", "来图", "给我张图", "给张图", "给个图",
    "来一张图", "随机一张", "来张好看的", "来张动漫图",
]


# ── 底层函数（保持向后兼容）────────────────────────────────

def parse_api_doc() -> dict:
    """使用 BeautifulSoup 解析 API 文档页面，提取接口信息"""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return {
            "api_url": IMAGE_API_URL,
            "method": "GET",
            "params": {},
            "note": "bs4 未安装，使用内置 API 定义",
        }

    try:
        resp = requests.get(IMAGE_DOC_URL, timeout=10, proxies={"http": "", "https": ""})
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")

        url_el = soup.select_one(".url[data-clipboard-text]")
        api_url = url_el.get("data-clipboard-text", IMAGE_API_URL) if url_el else IMAGE_API_URL

        method = "GET"
        for p in soup.select(".simpleTable"):
            text = p.get_text(strip=True)
            if "请求方式" in text:
                method = text.replace("请求方式：", "").strip()
                break

        return {
            "api_url": api_url,
            "method": method,
            "params": {},
        }
    except Exception:
        return {
            "api_url": IMAGE_API_URL,
            "method": "GET",
            "params": {},
        }


def query_random_image() -> Optional[dict]:
    """调用图片 API 获取随机动漫图片"""
    try:
        resp = requests.get(IMAGE_API_URL, timeout=15, proxies={"http": "", "https": ""})
        resp.encoding = "utf-8"
        data = resp.json()
        if data.get("code") == 200:
            return data
        return None
    except Exception:
        return None


def format_image_for_llm(data: dict) -> str:
    """将图片 API 返回数据格式化为 LLM 可读的文本"""
    url = data.get("url", "")
    return f"""【随机动漫图片】
图片地址：{url}

请在回复中以下面的格式展示图片：
![随机动漫图片]({url})

并向用户说明这是为您随机获取的一张高清动漫图片。"""


def detect_image_intent(message: str) -> bool:
    """检测用户消息是否包含获取随机图片的意图"""
    return any(kw in message for kw in IMAGE_KEYWORDS)


# ── 启动时解析 API 文档 ───────────────────────────────────────
_api_info = None


def get_api_info() -> dict:
    """获取 API 信息（带缓存）"""
    global _api_info
    if _api_info is None:
        _api_info = parse_api_doc()
    return _api_info


# ── 工具类（实现 BaseTool 接口）────────────────────────────

class ImageTool(BaseTool):
    name = "随机图片"
    description = "获取随机高清动漫图片"

    def detect_intent(self, message: str) -> bool:
        return detect_image_intent(message)

    def execute(self, message: str) -> ToolResult:
        data = query_random_image()
        if data:
            context = format_image_for_llm(data)
            return ToolResult(
                name=self.name,
                success=True,
                status="成功",
                context=context,
                data=data,
            )
        return ToolResult(
            name=self.name,
            success=False,
            status="请求失败",
            context="",
        )
