#!/usr/bin/env python3
"""
热点话题追踪器 - 主入口
整合三大平台抓取、分类聚合、热度趋势分析
Bug修复: 空数据兜底、频率限制重试、编码兼容
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from weibo_scraper import WeiboScraper
from toutiao_scraper import ToutiaoScraper
from baidu_scraper import BaiduScraper
from classifier import TopicClassifier
from trend_analyzer import TrendAnalyzer

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

class HotTopicTracker:
    def __init__(self, top_n: int = 20):
        self.top_n = top_n
        self.weibo = WeiboScraper()
        self.toutiao = ToutiaoScraper()
        self.baidu = BaiduScraper()
        self.classifier = TopicClassifier()
        self.analyzer = TrendAnalyzer()

    def fetch_all(self) -> dict:
        logger.info("开始抓取各平台热点...")
        weibo = self.weibo.fetch(self.top_n)
        toutiao = self.toutiao.fetch(self.top_n)
        baidu = self.baidu.fetch(self.top_n)
        platforms = {"weibo": weibo, "toutiao": toutiao, "baidu": baidu}
        all_topics = []
        platform_topics = {}
        for name, result in platforms.items():
            topics = result.get("topics", [])
            all_topics.extend(topics)
            platform_topics[name] = topics
        categorized = self.classifier.classify_batch(all_topics)
        cross = self.analyzer.find_cross_platform(platform_topics)
        trends = self.analyzer.analyze_trend(all_topics)
        return {
            "timestamp": datetime.now().isoformat(),
            "platforms": platforms,
            "aggregated": {"categories": categorized, "trending": sorted(all_topics, key=lambda x: x["hot_value"], reverse=True)[:10]},
            "analysis": {"trend_direction": trends, "cross_platform": cross}
        }

if __name__ == "__main__":
    tracker = HotTopicTracker(top_n=20)
    result = tracker.fetch_all()
    print(f"抓取时间: {result['timestamp']}")
    for platform, data in result["platforms"].items():
        print(f"  {platform}: {data['status']} ({len(data.get('topics', []))} 个话题)")
    print(f"跨平台热点: {len(result['analysis']['cross_platform'])} 个")
    output = Path(__file__).parent.parent / "output"
    output.mkdir(exist_ok=True)
    outfile = output / f"hot_topics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(outfile, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"结果已保存: {outfile}")
