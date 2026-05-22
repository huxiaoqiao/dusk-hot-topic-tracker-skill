"""
百度指数上升词抓取模块
Bug修复: 空数据兜底、频率限制重试、编码兼容
"""
import requests
import re
import json
import time
from typing import Dict
from urllib.parse import quote

class BaiduScraper:
    BASE_URL = "https://top.baidu.com/board"
    MAX_RETRIES = 3
    TIMEOUT = 10
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def _extract_json(self, html: str) -> dict:
        if isinstance(html, bytes):
            html = html.decode("utf-8", errors="replace")
        match = re.search(r"<!--s-data:(.*?)-->", html, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1).strip())
            except:
                return {}
        return {}

    def fetch(self, top_n: int = 20) -> Dict:
        for attempt in range(self.MAX_RETRIES):
            try:
                resp = self.session.get(self.BASE_URL, params={"tab": "realtime"}, timeout=self.TIMEOUT)
                if resp.status_code == 429:
                    time.sleep(2 ** attempt)
                    continue
                resp.raise_for_status()
                resp.encoding = "utf-8"
                data = self._extract_json(resp.text)
                cards = data.get("data", {}).get("cards", [])
                all_content = []
                for card in cards:
                    all_content.extend(card.get("content", []))
                if not all_content:
                    return {"status": "empty", "topics": [], "fetch_time": time.time()}
                topics = []
                for idx, item in enumerate(all_content[:top_n], 1):
                    word = item.get("word", "")
                    if isinstance(word, bytes):
                        word = word.decode("utf-8", errors="replace")
                    topics.append({
                        "rank": idx,
                        "title": word,
                        "hot_value": int(item.get("hotScore", 0) or 0),
                        "category": item.get("category", "其他"),
                        "url": f"https://www.baidu.com/s?wd={quote(word)}",
                        "platform": "baidu"
                    })
                return {"status": "success", "topics": topics, "fetch_time": time.time()}
            except Exception as e:
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                continue
        return {"status": "failed", "topics": [], "fetch_time": time.time()}
