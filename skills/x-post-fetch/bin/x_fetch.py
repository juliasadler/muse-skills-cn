#!/usr/bin/env python3
"""X 帖子获取：设置 SORSA_API_KEY 使用 Sorsa，否则使用 TWITTERAPI_IO_KEY。"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.parse
import urllib.request
import urllib.error

BASE = "https://api.twitterapi.io"
SORSA_KEY = os.environ.get("SORSA_API_KEY", "").strip()
PROVIDER = "sorsa" if SORSA_KEY else "twitterapi.io"


def _key() -> str:
    k = os.environ.get("TWITTERAPI_IO_KEY", "").strip()
    if not k:
        raise SystemExit("Set SORSA_API_KEY or TWITTERAPI_IO_KEY.")
    return k


def _fetch(path: str, params: dict, sorsa_path: str, payload: dict) -> dict:
    if SORSA_KEY:
        req = urllib.request.Request(
            f"https://api.sorsa.io/v3/{sorsa_path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        req.add_unredirected_header("ApiKey", SORSA_KEY)
    else:
        url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, method="GET")
        req.add_unredirected_header("X-API-Key", _key())
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{PROVIDER} HTTP {e.code}")


def _norm(t: dict) -> dict:
    a = t.get("user" if SORSA_KEY else "author") or {}
    return {
        "id": str(t.get("id")),
        "text": t.get("full_text" if SORSA_KEY else "text"),
        "user": a.get("display_name" if SORSA_KEY else "name"),
        "screen_name": a.get("username" if SORSA_KEY else "userName"),
        "created_at": t.get("created_at" if SORSA_KEY else "createdAt"),
        "likes": t.get("likes_count" if SORSA_KEY else "likeCount"),
        "rts": t.get("retweet_count" if SORSA_KEY else "retweetCount"),
        "replies": t.get("reply_count" if SORSA_KEY else "replyCount"),
        "url": t.get("url") or f"https://x.com/i/status/{t.get('id')}",
    }


def _tweet_id(url_or_id: str) -> str:
    m = re.search(r"(?:status/)(\d+)", url_or_id)
    return m.group(1) if m else url_or_id.strip()


def cmd_search(args):
    d = _fetch("/twitter/tweet/advanced_search", {"query": args.keyword, "queryType": "Latest"},
               "search-tweets", {"query": args.keyword, "order": "latest"})
    tweets = d.get("tweets") or []
    out = [_norm(t) for t in tweets[: args.limit]]
    print(json.dumps({"provider": PROVIDER, "tweets": out},
                     ensure_ascii=False, indent=2))


def cmd_tweet(args):
    tid = _tweet_id(args.id)
    d = _fetch("/twitter/tweets", {"tweet_ids": tid}, "tweet-info", {"tweet_link": tid})
    tweets = [d] if SORSA_KEY and d.get("id") else d.get("tweets") or []
    if not tweets:
        raise SystemExit("tweet not found")
    print(json.dumps({"provider": PROVIDER, "tweet": _norm(tweets[0])},
                     ensure_ascii=False, indent=2))


def cmd_replies(args):
    tid = _tweet_id(args.id)
    d = _fetch("/twitter/tweet/replies/v2", {"tweetId": tid}, "comments", {"tweet_link": tid})
    tweets = d.get("tweets") or []
    out = [_norm(t) for t in tweets[: args.limit]]
    print(json.dumps({"provider": PROVIDER, "tweets": out},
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
