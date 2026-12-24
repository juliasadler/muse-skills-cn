---
name: "x-post-fetch"
description: "通过 TikHub API 获取 X（Twitter）帖子内容：关键词搜索、单帖读取、评论读取，统一输出字段。"
---

# X 帖子获取（TikHub）

走 TikHub 代理 API，不碰任何非官方抓取手段。原 TwitterAPI.io 已于 2026-12-19 停服，2026-12-24 起改走 TikHub。

## 认证

`TIKHUB_API_KEY` 环境变量，请求头 `Authorization: Bearer <key>`：

```bash
export TIKHUB_API_KEY="your-key"
```

## 接口

Base: `https://api.tikhub.io`

```bash
# 关键词搜索
curl -s "https://api.tikhub.io/api/v1/twitter/web/fetch_search_timeline?keyword=<关键词>&search_type=Latest" \
  -H "Authorization: Bearer <key>"

# 单帖读取
curl -s "https://api.tikhub.io/api/v1/twitter/web/fetch_tweet_detail?tweet_id=<id>" \
  -H "Authorization: Bearer <key>"

# 评论读取
curl -s "https://api.tikhub.io/api/v1/twitter/web/fetch_post_comments?tweet_id=<id>" \
  -H "Authorization: Bearer <key>"
```

## 统一输出字段

`id / text / user / screen_name / created_at / likes / rts / replies / url`。

## 工具

`./bin/x_fetch.py`（Python 3，stdlib only）：

```bash
export TIKHUB_API_KEY="your-key"
./bin/x_fetch.py search "关键词" --limit 20
./bin/x_fetch.py tweet <帖子ID或链接>
./bin/x_fetch.py replies <帖子ID> --limit 20
```

## 注意事项

- TikHub 按次计费（约 $0.001/次），免费额度有限，控制调用量；
- 控制请求频率，避免触发限流（429 后停下，不要降频重试）。
