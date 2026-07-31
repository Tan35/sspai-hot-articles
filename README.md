# sspai-hot-articles

少数派 (sspai.com) 指定日期热门文章查询工具。

## 用法

```bash
# 昨天最火
python scripts/fetch_sspai.py --date yesterday

# 指定日期
python scripts/fetch_sspai.py --date 2026-07-30

# 只看前 3 篇
python scripts/fetch_sspai.py --date yesterday --top 3

# JSON 输出（含摘要）
python scripts/fetch_sspai.py --date yesterday --json
```

## 热度判定

充电数 (`like_count`) 为主，评论数 (`comment_count`) 为辅。少数派不公开阅读量。

## 数据源

少数派前端 JSON 接口 `GET /api/v1/article/index/page/get`，无鉴权。以 `released_time`（正式发布时间）为准，而非 `created_time`（草稿创建时间）。

## 依赖

纯 Python 标准库，无第三方依赖。Python 3.7+。
