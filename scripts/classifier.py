"""
话题分类器
基于关键词匹配的多标签分类
"""
import re
from typing import List, Dict
from collections import defaultdict

class TopicClassifier:
    CATEGORY_KEYWORDS = {
        "娱乐": ["明星", "演员", "歌手", "电影", "电视剧", "综艺", "演唱会", "娱乐圈", "网红"],
        "科技": ["AI", "人工智能", "芯片", "5G", "手机", "电脑", "互联网", "科技", "机器人"],
        "财经": ["股市", "股票", "基金", "理财", "房价", "房地产", "银行", "经济", "投资"],
        "社会": ["社会", "民生", "教育", "医疗", "养老", "就业", "交通", "警察", "政策"],
        "体育": ["足球", "篮球", "NBA", "世界杯", "奥运会", "运动员", "比赛", "冠军"],
        "国际": ["美国", "俄罗斯", "日本", "韩国", "欧洲", "外交", "战争", "国际", "全球"],
        "教育": ["高考", "考研", "大学", "老师", "学生", "考试", "教育部", "留学"],
        "健康": ["健康", "医疗", "疾病", "病毒", "疫苗", "医生", "医院", "健身", "养生"]
    }

    def __init__(self):
        self.category_patterns = {}
        for cat, keywords in self.CATEGORY_KEYWORDS.items():
            pattern = "|".join([re.escape(kw) for kw in keywords])
            self.category_patterns[cat] = re.compile(pattern, re.IGNORECASE)

    def classify(self, title: str) -> str:
        scores = defaultdict(int)
        for cat, pattern in self.category_patterns.items():
            scores[cat] = len(pattern.findall(title))
        if not any(scores.values()):
            return "其他"
        return max(scores.items(), key=lambda x: x[1])[0]

    def classify_batch(self, topics: List[Dict]) -> Dict:
        categorized = defaultdict(list)
        for topic in topics:
            cat = self.classify(topic.get("title", ""))
            topic["category"] = cat
            categorized[cat].append(topic)
        return dict(categorized)
