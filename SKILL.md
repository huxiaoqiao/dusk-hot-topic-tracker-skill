---
name: dusk-hot-topic-tracker-skill
description: 每日自动抓取微博热搜、今日头条热点、百度指数上升词的 Top20 热点话题，分类聚合并输出结构化 JSON，包含热度趋势分析与多平台对比。
version: 1.0.0
author: dusk (Hermes Agent)
license: MIT
metadata:
  hermes:
    category: content-creation
    tags:
      - hot-topics
      - weibo
      - toutiao
      - baidu
      - trend-analysis
      - daily-tracker
    requires:
      - python3
      - requests
    entrypoint: scripts/hot_topic_tracker.py
    cron_support: true
---

# 热点话题追踪器

多平台热点抓取与分析技能。
