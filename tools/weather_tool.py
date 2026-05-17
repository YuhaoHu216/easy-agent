"""
天气查询工具模块
使用 requests 和 BeautifulSoup (bs4) 解析 API 文档页面，
并调用天气 API 获取城市天气数据。
"""
import re
import json
import requests
from typing import Optional


# ── 天气 API 配置 ────────────────────────────────────────────
WEATHER_API_URL = "https://api.52vmy.cn/api/query/tian"
WEATHER_DOC_URL = "https://api.52vmy.cn/doc/query/tian.html"


def parse_api_doc() -> dict:
    """使用 BeautifulSoup 解析 API 文档页面，提取接口信息"""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        # bs4 未安装时，直接返回已知的 API 信息
        return {
            "api_url": WEATHER_API_URL,
            "method": "GET",
            "params": {"city": "城市名称（如：北京、上海、成都）"},
            "note": "bs4 未安装，使用内置 API 定义",
        }

    try:
        resp = requests.get(WEATHER_DOC_URL, timeout=10, proxies={"http": "", "https": ""})
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")

        # 提取接口地址
        url_el = soup.select_one(".url[data-clipboard-text]")
        api_url = url_el.get("data-clipboard-text", WEATHER_API_URL) if url_el else WEATHER_API_URL

        # 提取请求方式
        method = "GET"
        for p in soup.select(".simpleTable"):
            text = p.get_text(strip=True)
            if "请求方式" in text:
                method = text.replace("请求方式：", "").strip()
                break

        return {
            "api_url": api_url,
            "method": method,
            "params": {"city": "城市名称"},
        }
    except Exception:
        return {
            "api_url": WEATHER_API_URL,
            "method": "GET",
            "params": {"city": "城市名称"},
        }


def query_weather(city: str) -> Optional[dict]:
    """调用天气 API 查询城市天气"""
    try:
        resp = requests.get(WEATHER_API_URL, params={"city": city}, timeout=10, proxies={"http": "", "https": ""})
        resp.encoding = "utf-8"
        data = resp.json()
        if data.get("code") == 200:
            return data["data"]
        return None
    except Exception:
        return None


def format_weather_for_llm(data: dict) -> str:
    """将原始天气数据格式化为 LLM 可读的文本"""
    current = data.get("current", {})
    warning = data.get("warning", {})
    living = data.get("living", [])

    lines = [
        f"【{data.get('city', '未知')} 天气实况】",
        f"温度：{current.get('temp', 'N/A')}℃",
        f"天气：{current.get('weather', 'N/A')}",
        f"湿度：{current.get('humidity', 'N/A')}",
        f"风力：{current.get('wind', 'N/A')} {current.get('windSpeed', '')}",
        f"空气质量：{current.get('air', 'N/A')}（PM2.5: {current.get('air_pm25', 'N/A')}）",
        f"能见度：{current.get('visibility', 'N/A')}",
        f"更新时间：{current.get('time', data.get('time', 'N/A'))}",
    ]

    if warning and warning.get("warning"):
        lines.append(f"\n⚠️ 预警：{warning.get('wind', '')}{warning.get('color', '')}预警")
        lines.append(f"   {warning['warning']}")

    if living:
        lines.append("\n【生活指数】")
        for item in living[:10]:
            lines.append(f"  {item['name']}：{item['index']} — {item['tips']}")

    return "\n".join(lines)


# ── 天气意图识别 ──────────────────────────────────────────────

# 天气相关关键词
WEATHER_KEYWORDS = [
    "天气", "下雨", "温度", "气温", "刮风", "风力", "风大",
    "湿度", "空气质量", "pm2.5", "雾霾", "晴天", "阴天",
    "多云", "暴雨", "台风", "下雪", "紫外线", "穿衣",
    "热不热", "冷不冷", "会不会下雨", "带伞", "限行",
    "出行指数", "旅游指数", "洗车指数", "运动指数",
    "感冒指数", "舒适度", "能见度",
]


def detect_weather_intent(message: str) -> bool:
    """检测用户消息是否包含天气查询意图"""
    return any(kw in message for kw in WEATHER_KEYWORDS)


def extract_city(message: str) -> Optional[str]:
    """从用户消息中提取城市名称"""

    # 先尝试从常见城市名中匹配（最准确）
    common_cities = [
        "北京", "上海", "广州", "深圳", "杭州", "成都", "武汉",
        "南京", "西安", "重庆", "长沙", "天津", "苏州", "郑州",
        "青岛", "大连", "厦门", "福州", "合肥", "济南", "哈尔滨",
        "沈阳", "昆明", "贵阳", "南宁", "拉萨", "乌鲁木齐", "呼和浩特",
        "石家庄", "太原", "兰州", "银川", "西宁", "长春", "南昌",
        "海口", "三亚", "雅安", "都江堰", "温江",
    ]
    for city in common_cities:
        if city in message:
            return city

    # 正则提取（带前后缀清洗）
    patterns = [
        r"(.+?)的天气",
        r"(.+?)天气",
        r"天气.*?(.+?)(?:的|$)",
        r"查(?:询)?(.+?)(?:天气|$)",
        r"(.+?)下不下雨",
        r"(.+?)温度",
        r"(.+?)气温",
        r"(.+?)空气质量",
        r"(.+?)(?:热不热|冷不冷)",
        r"(.+?)会下雨吗",
        r"(?:在|去)(.+?)(?:天气|的)",
    ]

    # 常见前缀/后缀需要去除
    prefixes = ["今天", "明天", "后天", "查询", "查一下", "查", "看下", "看一下"]
    suffixes = ["那边", "那里", "怎么样", "如何"]

    for pattern in patterns:
        m = re.search(pattern, message)
        if m:
            city = m.group(1).strip()
            for prefix in prefixes:
                if city.startswith(prefix):
                    city = city[len(prefix):]
            for suffix in suffixes:
                if city.endswith(suffix):
                    city = city[:-len(suffix)]
            if city and len(city) <= 10:
                return city

    return None


# ── 启动时解析 API 文档 ───────────────────────────────────────
_api_info = None


def get_api_info() -> dict:
    """获取 API 信息（带缓存）"""
    global _api_info
    if _api_info is None:
        _api_info = parse_api_doc()
    return _api_info
