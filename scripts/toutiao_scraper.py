"""
今日头条热点抓取模块
Bug修复: 空数据兜底、频率限制重试、编码兼容
"""
import requests
import time
from typing import Dict
from urllib.parse import quote

class ToutiaoScraper:
    BASE_URL = "https://www.toutiao.com/hot-event/hot-board/"
    MAX_RETRIES = 3
    TIMEOUT = 10
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
        "Referer": "https://www.toutiao.com/",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def fetch(self, top_n: int = 20) -> Dict:
        for attempt in range(self.MAX_RETRIES):
            try:
                resp = self.session.get(self.BASE_URL, params={"origin": "toutiao_pc"}, timeout=self.TIMEOUT)
                if resp.status_code == 429:
                    time.sleep(2 ** attempt)
                    continue
                resp.raise_for_status()
                resp.encoding = resp.apparent_encoding or "utf-8"
                data = resp.json()
                hot_list = data.get("data", [])
                if not hot_list:
                    return {"status": "empty", "topics": [], "fetch_time": time.time()}
                topics = []
                for idx, item in enumerate(hot_list[:top_n], 1):
                    title = item.get("Title", "")
                    if isinstance(title, bytes):
                        title = title.decode("utf-8", errors="replace")
                    topics.append({
                        "rank": idx,
                        "title": title,
                        "hot_value": int(item.get("HotValue", 0) or 0),
                        "category": item.get("Category", "其他"),
                        "url": f"https://www.toutiao.com/search/?keyword={quote(title)}",
                        "platform": "toutiao"
                    })
                return {"status": "success", "topics": topics, "fetch_time": time.time()}
            except Exception as e:
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                continue
        return {"status": "failed", "topics": [], "fetch_time": time.time()}
