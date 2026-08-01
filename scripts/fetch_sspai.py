#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch 少数派 (sspai.com) articles and rank by popularity for a given date.

数据源: https://sspai.com/api/v1/article/index/page/get (站方前端 JSON 接口, 无鉴权)
热度口径: 先按充电数 like_count 降序, 充电数相同时再按评论数 comment_count 降序。
重要: 用 released_time (正式发布时间, UTC+8) 判断发布日期, 不是 created_time。

用法:
  python fetch_sspai.py --date 2026-07-30            # 指定日期
  python fetch_sspai.py --date yesterday             # 昨天
  python fetch_sspai.py --date today --top 5         # 今天前 5
  python fetch_sspai.py --date 2026-07-30 --json     # JSON 输出(含摘要)
"""

import argparse
import datetime
import json
import sys
import urllib.request

API = "https://sspai.com/api/v1/article/index/page/get"
POST_URL = "https://sspai.com/post/{}"
TZ = datetime.timezone(datetime.timedelta(hours=8))  # 北京时间 UTC+8
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
PAGE_LIMIT = 50


def ensure_utf8():
    """Windows 控制台默认 GBK 会乱码, 强制 UTF-8 输出。"""
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def fetch_page(limit=50, offset=0):
    url = "{}?limit={}&offset={}".format(API, limit, offset)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("data") or []


def parse_date(raw):
    now = datetime.datetime.now(TZ).date()
    if raw == "today":
        return now
    if raw == "yesterday":
        return now - datetime.timedelta(days=1)
    try:
        return datetime.datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "must be YYYY-MM-DD / today / yesterday") from exc


def positive_int(raw):
    try:
        value = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if value < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def day_bounds(date_obj):
    """目标日期的 [00:00, 次日00:00) 的 unix 时间戳 (UTC+8)。"""
    start = datetime.datetime(date_obj.year, date_obj.month, date_obj.day,
                              0, 0, 0, tzinfo=TZ)
    end = start + datetime.timedelta(days=1)
    return int(start.timestamp()), int(end.timestamp())


def fmt_ts(unix):
    if not unix:
        return "-"
    return datetime.datetime.fromtimestamp(int(unix), TZ).strftime("%Y-%m-%d %H:%M")


def main():
    ap = argparse.ArgumentParser(description="少数派指定日期最热文章查询")
    ap.add_argument("--date", required=True, type=parse_date,
                    help="目标日期 YYYY-MM-DD / today / yesterday")
    ap.add_argument("--top", type=positive_int, default=10,
                    help="输出前 N 篇 (默认 10)")
    ap.add_argument("--max-pages", type=positive_int, default=40,
                    help="最多请求页数 (默认 40)")
    ap.add_argument("--json", action="store_true", help="JSON 输出 (含摘要)")
    args = ap.parse_args()

    target = args.date
    start_ts, end_ts = day_bounds(target)

    hits = []
    offset = 0
    for _ in range(args.max_pages):
        page = fetch_page(PAGE_LIMIT, offset)
        if not page:
            break
        for a in page:
            rt = a.get("released_time") or 0
            if start_ts <= rt < end_ts:
                hits.append(a)
        # 本页最早一篇已早于目标日 -> 列表按时间倒序, 无需继续翻页
        oldest = min((a.get("released_time") or 0) for a in page)
        if oldest < start_ts:
            break
        offset += len(page)

    hits.sort(key=lambda a: ((a.get("like_count") or 0),
                             (a.get("comment_count") or 0)), reverse=True)

    if args.json:
        out = []
        for i, a in enumerate(hits[: args.top], 1):
            out.append({
                "rank": i,
                "id": a.get("id"),
                "title": a.get("title"),
                "author": (a.get("author") or {}).get("nickname", ""),
                "url": POST_URL.format(a.get("id")),
                "like_count": a.get("like_count") or 0,
                "comment_count": a.get("comment_count") or 0,
                "summary": a.get("summary") or "",
                "released_time": fmt_ts(a.get("released_time")),
            })
        print(json.dumps({
            "date": target.isoformat(),
            "total_on_date": len(hits),
            "articles": out,
        }, ensure_ascii=False, indent=2))
        return

    total = len(hits)
    top_n = min(args.top, total) if total else 0
    print("少数派 {} 当天正式发布 {} 篇, 按热度排序前 {}:\n".format(
        target, total, top_n))
    print("排名\t充电\t评论\t发布时间\t\t作者\t标题")
    for i, a in enumerate(hits[: args.top], 1):
        print("{}\t{}\t{}\t{}\t{}\t{}".format(
            i,
            a.get("like_count") or 0,
            a.get("comment_count") or 0,
            fmt_ts(a.get("released_time")),
            (a.get("author") or {}).get("nickname", "")[:8],
            a.get("title")))
        print("\t-> {}".format(POST_URL.format(a.get("id"))))


if __name__ == "__main__":
    ensure_utf8()
    main()
