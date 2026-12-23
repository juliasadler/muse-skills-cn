---
name: "x-post-fetch"
description: "通过第三方 API 获取 X（Twitter）帖子内容：关键词搜索、单帖读取、评论读取，统一输出字段。"
---

# X 帖子获取

## 使用 Sorsa

设置独立的环境变量 `SORSA_API_KEY` 后，脚本优先使用 Sorsa，输出的 `provider` 为 `sorsa`。
每条命令向 Sorsa 发送关键词或帖子 ID，可能产生费用。搜索和评论只读取第一页，再按 `--limit` 截取。

三个接口均向 `https://api.sorsa.io/v3` 发送 JSON POST 请求，用 `ApiKey` 请求头认证：

- 搜索：`/search-tweets`，传入 `query` 和 `order="latest"`。
- 单帖：`/tweet-info`，传入 `tweet_link`，直接返回帖子对象。
- 评论：`/comments`，传入 `tweet_link`，从 `tweets` 读取评论。

## 旧版 TwitterAPI.io 配置

未设置 `SORSA_API_KEY` 时保留原来的调用方式。两个服务的密钥不通用。

`TWITTERAPI_IO_KEY` 环境变量，请求头 `X-API-Key`（HTTP 头大小写不敏感）：

```bash
export TWITTERAPI_IO_KEY="your-key"
```

## 接口

Base: `https://api.twitterapi.io`

```bash
# 关键词搜索
curl -s "https://api.twitterapi.io/twitter/tweet/advanced_search?query=<关键词>&queryType=Latest" \
  -H "X-API-Key: $TWITTERAPI_IO_KEY"

# 单帖读取
curl -s "https://api.twitterapi.io/twitter/tweets?tweet_ids=<id>" \
  -H "X-API-Key: $TWITTERAPI_IO_KEY"

# 评论读取
curl -s "https://api.twitterapi.io/twitter/tweet/replies/v2?tweetId=<id>" \
  -H "X-API-Key: $TWITTERAPI_IO_KEY"
```

## 统一输出字段

`id / text / user / screen_name / created_at / likes / rts / replies / url`。

## 工具

`./bin/x_fetch.py`（Python 3，stdlib only）：

```bash
export SORSA_API_KEY="your-key"
./bin/x_fetch.py search "关键词" --limit 20
./bin/x_fetch.py tweet <帖子ID或链接>
./bin/x_fetch.py replies <帖子ID> --limit 20
```
