#!/usr/bin/env python3
"""X 帖子获取：TikHub 通道最小客户端（搜索 / 单帖 / 评论）。

TwitterAPI.io 已于 2026-12-19 停服，本客户端改走 TikHub。
Auth: export TIKHUB_API_KEY="your-key"
Docs: https://api.tikhub.io
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.parse
import urllib.request
import urllib.error

BASE = "https://api.tikhub.io"


def _key() -> str:
    k = os.environ.get("TIKHUB_API_KEY", "").strip()
    if not k:
        raise SystemExit("TIKHUB_API_KEY is not set.")
    return k


def _get(path: str, params: dict) -> dict:
    url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", "Bearer " + _key())
    req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36")
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        raise SystemExit(f"HTTP {e.code}: {body}")


def _norm(t: dict) -> dict:
    a = t.get("author") or {}
    tid = t.get("tweet_id") or t.get("id")
    screen = t.get("screen_name") or a.get("screen_name")
    return {
        "id": str(tid) if tid else None,
        "text": t.get("text"),
        "user": a.get("name"),
        "screen_name": screen,
        "created_at": t.get("created_at"),
        "likes": t.get("likes", t.get("favorites")),
        "rts": t.get("retweets"),
        "replies": t.get("replies"),
        "url": f"https://x.com/{screen}/status/{tid}" if screen and tid
               else (f"https://x.com/i/status/{tid}" if tid else None),
    }


def _tweet_id(url_or_id: str) -> str:
    m = re.search(r"(?:status/)(\d+)", url_or_id)
    return m.group(1) if m else url_or_id.strip()


def cmd_search(args):
    d = _get("/api/v1/twitter/web/fetch_search_timeline",
             {"keyword": args.keyword, "search_type": "Latest"})
    timeline = (d.get("data") or {}).get("timeline") or []
    tweets = [t for t in timeline if t.get("type") == "tweet"]
    out = [_norm(t) for t in tweets[: args.limit]]
    print(json.dumps({"provider": "tikhub", "tweets": out},
                     ensure_ascii=False, indent=2))


def cmd_tweet(args):
    tid = _tweet_id(args.id)
    d = _get("/api/v1/twitter/web/fetch_tweet_detail", {"tweet_id": tid})
    data = d.get("data") or {}
    if not data:
        raise SystemExit("tweet not found")
    data.setdefault("id", tid)
    print(json.dumps({"provider": "tikhub", "tweet": _norm(data)},
                     ensure_ascii=False, indent=2))


def cmd_replies(args):
    tid = _tweet_id(args.id)
    d = _get("/api/v1/twitter/web/fetch_post_comments", {"tweet_id": tid})
    thread = (d.get("data") or {}).get("thread") or []
    out = [_norm(t) for t in thread[: args.limit]]
    print(json.dumps({"provider": "tikhub", "tweets": out},
                     ensure_ascii=False, indent=2))


def main():
    p = argparse.ArgumentParser(prog="x_fetch")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="关键词搜索")
    s.add_argument("keyword")
    s.add_argument("--limit", type=int, default=20)

    t = sub.add_parser("tweet", help="单帖读取")
    t.add_argument("id", help="帖子 ID 或链接")

    r = sub.add_parser("replies", help="评论读取")
    r.add_argument("id", help="帖子 ID 或链接")
    r.add_argument("--limit", type=int, default=20)

    a = p.parse_args()
    {"search": cmd_search, "tweet": cmd_tweet, "replies": cmd_replies}[a.cmd](a)


if __name__ == "__main__":
    main()
