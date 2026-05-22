"""
热度趋势分析模块
跨平台话题发现、趋势方向判断
"""
from typing import List, Dict
from collections import defaultdict
from difflib import SequenceMatcher

class TrendAnalyzer:
    def __init__(self, threshold: float = 0.6):
        self.threshold = threshold

    def _similarity(self, a: str, b: str) -> float:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def find_cross_platform(self, all_topics: Dict) -> List[Dict]:
        flat = []
        for platform, topics in all_topics.items():
            for t in topics:
                flat.append({"title": t["title"], "platform": platform, "hot_value": t["hot_value"], "rank": t["rank"]})
        clusters = []
        used = set()
        for i, ta in enumerate(flat):
            if i in used:
                continue
            cluster = {"title": ta["title"], "platforms": [ta["platform"]], "total_heat": int(ta["hot_value"]) if isinstance(ta["hot_value"], (str, int)) else 0}
            used.add(i)
            for j, tb in enumerate(flat[i+1:], i+1):
                if j in used:
                    continue
                if self._similarity(ta["title"], tb["title"]) >= self.threshold:
                    cluster["platforms"].append(tb["platform"])
                    cluster["total_heat"] += int(tb["hot_value"]) if isinstance(tb["hot_value"], (str, int)) else 0
                    used.add(j)
            cluster["platforms"] = list(set(cluster["platforms"]))
            if len(cluster["platforms"]) >= 2:
                clusters.append(cluster)
        clusters.sort(key=lambda x: (len(x["platforms"]), x["total_heat"]), reverse=True)
        return clusters

    def analyze_trend(self, topics: List[Dict]) -> Dict:
        trends = {}
        for t in topics:
            rank = t["rank"]
            direction = "rising" if rank <= 5 else ("stable" if rank <= 10 else "declining")
            trends[t["title"]] = {"direction": direction, "current_rank": rank}
        return trends
