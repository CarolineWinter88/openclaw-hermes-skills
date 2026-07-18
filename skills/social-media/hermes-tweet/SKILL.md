---
name: hermes-tweet
description: "Hermes Agent X/Twitter 插件：搜索推文、读取回复、查询用户、监控趋势、发布推文、发送 DM，并通过 Xquik 对写操作做审批门控。"
version: 1.0.0
author: Xquik
tags: [hermes-agent, twitter, x, xquik, tweet-search, tweet-posting, social-media, automation]
related_skills: [hot-trend-monitor, weibo-user-analysis, xiaohongshu-publishing]
---

# Hermes Tweet：X/Twitter 自动化插件

## 概述

Hermes Tweet 是 Hermes Agent 的原生 X/Twitter plugin workflow。它把
Xquik 的 X automation API 接入 Hermes，让 Agent 可以做 tweet search、
search Twitter、search X、读取推文回复、查询用户、监控趋势、导出 followers、
发布推文、回复推文、发送 DM，以及执行其他需要用户批准的 X 动作。

核心原则：

1. 先用 `tweet_explore` 查找准确的 `/api/v1/...` endpoint。
2. 读操作优先走 `tweet_read`。
3. 写操作、私有账号操作、monitor/webhook/extraction job 等只在用户批准后走
   `tweet_action`。

## 适用场景

当用户提出这些需求时使用：

- 搜索推文：`search tweets`、`search Twitter`、`search X`
- 读取回复：`read tweet replies`、分析 conversation
- 查询账号：look up users、读取 profile、media、account state
- 监控趋势：monitor tweets、trends、热点变化
- 导出数据：export followers、extraction jobs
- 账号动作：post tweets、post replies、send DMs、follow、like、retweet
- Hermes Agent 社交媒体自动化，但需要把读工具和写工具分开管理

不适用：

- 用户只贴了一段文本或一个链接，只需要普通总结
- Hermes Tweet 插件没有安装
- 用户没有配置 `XQUIK_API_KEY`，但任务需要真实 API 读取

## 安装

推荐用 Hermes 插件方式安装：

```bash
hermes plugins install Xquik-dev/hermes-tweet --enable
```

也可以把 PyPI 包装进 Hermes Python 环境：

```bash
uv pip install --python ~/.hermes/hermes-agent/venv/bin/python hermes-tweet
hermes plugins enable hermes-tweet
```

配置环境变量：

```bash
export XQUIK_API_KEY="xq_..."
export HERMES_TWEET_ENABLE_ACTIONS="false"
```

`HERMES_TWEET_ENABLE_ACTIONS=false` 是默认安全模式。它适合无人值守的趋势
监控、推文搜索、账号检查、回复读取、草稿准备和报告生成。

只有当流程包含明确的用户批准步骤时，才启用：

```bash
export HERMES_TWEET_ENABLE_ACTIONS="true"
```

## 工具分工

| 工具 | 用途 |
|------|------|
| `tweet_explore` | 搜索 Xquik endpoint catalog，不需要 API call |
| `tweet_read` | 调用 catalog 中的 read-only endpoints |
| `tweet_action` | 调用写操作或私有 endpoints；默认隐藏或禁用 |

## 标准流程

### 1. 先查 endpoint

用具体的搜索意图调用 `tweet_explore`：

```json
{"query":"tweet search","method":"GET"}
```

常用查询词：

- `tweet search`
- `read tweet replies`
- `look up user`
- `monitor tweets`
- `export followers`
- `post tweet`
- `post reply`
- `send DM`
- `trends`

### 2. 优先读操作

如果 catalog 返回的是非 action 的 `GET` endpoint，用 `tweet_read`：

```json
{"path":"/api/v1/x/tweets/search","query":{"q":"Hermes Agent","limit":25}}
```

适合：

- 舆情监控
- 趋势分析
- 用户画像
- 回复读取
- 竞品或品牌关键词检索
- 发布前草稿准备

### 3. 写操作必须审批

以下操作必须先说明 endpoint、method、payload，并等待用户确认：

- 发推、删推、回复、引用
- 发送 DM
- follow、like、retweet
- monitor/webhook 变更
- extraction job、media 或其他私有账号动作

批准后才调用 `tweet_action`：

```json
{"path":"/api/v1/x/tweets","method":"POST","body":{"account":"@example","text":"Hello from Hermes Tweet"},"reason":"Post the user-approved tweet."}
```

## 验证

安装或升级后运行：

```bash
hermes plugins enable hermes-tweet
hermes tools list
```

预期：

- `hermes-tweet` toolset 出现在工具列表
- 没有 `XQUIK_API_KEY` 时，`tweet_explore` 仍可用于 endpoint discovery
- 配好 `XQUIK_API_KEY` 后，`tweet_read` 可以读取公开 read endpoints
- `tweet_action` 在 `HERMES_TWEET_ENABLE_ACTIONS=true` 前保持隐藏或不可用

## 注意事项

1. 不要猜 endpoint path，必须先用 `tweet_explore`
2. 不要在 prompt、工具参数、日志或 issue 里写 API key、cookie、token、密码
3. 无人值守 cron/session 不要启用 `tweet_action`
4. 写操作失败后，不要绕过策略、权限或账号状态错误改走其他路线
5. 修改环境变量后，如果 Hermes 已经在运行，要 reload 或重启 session
6. 对外说明时只讲用户价值：search tweets、read replies、post tweets、send DMs、
   monitor trends，不暴露内部实现细节

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.

## 参考链接

- Repository: https://github.com/Xquik-dev/hermes-tweet
- PyPI: https://pypi.org/project/hermes-tweet/
- Guide: https://docs.xquik.com/guides/hermes-tweet
