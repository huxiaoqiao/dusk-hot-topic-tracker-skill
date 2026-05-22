"""
微博热搜抓取模块
Bug修复: 空数据兜底、频率限制重试、编码兼容
"""
import requests
import time
from typing import Dict
from urllib.parse import quote

class WeiboScraper:
    BASE_URL = "https://weibo.com/ajax/side/hotSearch"
    MAX_RETRIES = 3
    TIMEOUT = 10
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
        "Referer": "https://weibo.com/",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def fetch(self, top_n: int = 20) -> Dict:
        for attempt in range(self.MAX_RETRIES):
            try:
                resp = self.session.get(self.BASE_URL, timeout=self.TIMEOUT)
                if resp.status_code == 429:
                    time.sleep(2 ** attempt)
                    continue
                resp.raise_for_status()
                resp.encoding = resp.apparent_encoding or "utf-8"
                data = resp.json()
                realtime = data.get("data", {}).get("realtime", [])
                if not realtime:
                    return {"status": "empty", "topics": [], "fetch_time": time.time()}
                topics = []
                for idx, item in enumerate(realtime[:top_n], 1):
                    word = item.get("word", "")
                    if isinstance(word, bytes):
                        word = word.decode("utf-8", errors="replace")
                    topics.append({
                        "rank": idx,
                        "title": word,
                        "hot_value": int(item.get("num", 0) or 0),
                        "category": item.get("category", "其他"),
                        "url": f"https://s.weibo.com/weibo?q={quote(word)}",
                        "platform": "weibo"
                    })
                return {"status": "success", "topics": topics, "fetch_time": time.time()}
            except Exception as e:
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                continue
        return {"status": "failed", "topics": [], "fetch_time": time.time()}
