---
name: hot-trend-monitor
description: "多平台热点监控与AI趋势分析：聚合微博/知乎/B站/头条等平台热搜，AI筛选、趋势分析、多渠道推送。灵感来自 TrendRadar，但纯用 Hermes 原生工具链实现"
version: 1.0.0
author: 及时雨
tags: [trend-monitor, hot-search, social-media-monitoring, AI-analysis, multi-channel-push, cronjob]
related_skills: [weibo-user-analysis, chrome-devtools-web-automation, blogwatcher, stock-analysis]
---

# 多平台热点监控与 AI 趋势分析

## 概述

本技能实现了类似 TrendRadar 的核心能力，但完全基于 Hermes Agent 原生工具链（Chrome DevTools、web_search、cronjob、send_message、LLM 分析），无需额外部署。

**三大能力：**
1. **数据采集** — 多平台热点聚合（微博、知乎、B站等）+ RSS 订阅
2. **AI 分析** — 热点趋势分析、情感洞察、跨平台对比
3. **主动推送** — 通过微信/Telegram/邮箱等渠道推送分析简报

## 使用方式

### 方式一：一次性热点分析（手动运行）

```
小雨，帮我看看今天有什么热点？
小雨，分析一下微博热搜上 AI 相关的话题趋势
小雨，对比一下今天微博和知乎的热榜差异
```

### 方式二：定时自动监控（cronjob）

```
小雨，帮我每天早中晚各监控一次热点趋势
小雨，设置一个定时任务，每小时拉取微博热搜，有 AI 相关新闻就通知我
```

## 数据采集方式

### 平台对接方案

| 平台 | 采集方式 | 是否需要登录 | 实现方法 |
|------|---------|-------------|---------|
| **微博热搜** | curl API | 否 | `curl -s 'https://weibo.com/ajax/side/hotSearch'` 直接获取 JSON 热搜榜 |
| **知乎热榜** | Chrome DevTools | 否（游客可看） | 访问 `https://www.zhihu.com/hot` 或 API |
| **B站热搜** | curl / web_extract | 否 | `https://api.bilibili.com/x/web-interface/popular` 或 web_extract |
| **百度热搜** | Chrome DevTools | 否 | 访问 `https://top.baidu.com/board` 抓取 |
| **今日头条** | Chrome DevTools | 否 | 访问热搜页面抓取 |
| **抖音热搜** | web_extract | 否 | 公开热搜接口 |
| **贴吧热议** | web_extract | 否 | 公开接口 |
| **财联社** | web_extract | 否 | RSS 或页面 |
| **RSS 订阅** | web_extract / curl | 否 | RSS/Atom XML 解析 |

### 推荐快速采集方案（优先级从高到低）

#### 1. 微博热搜（最快，无登录，结构化 JSON）

```bash
curl -s 'https://weibo.com/ajax/side/hotSearch' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' \
  -H 'Referer: https://weibo.com/'
```

返回 `data.realtime[]`，每个条目包含：
- `word`: 热搜词
- `raw_hot`: 热度值（数值越大越热）
- `rank`: 排名
- `icon_desc`: 标签（`热`/`沸`/`新`/`爆`）
- `flag`: 话题分类（社会/娱乐等，数值）
- `topic_ad`: 是否广告

#### 2. B站热门

```bash
curl -s 'https://api.bilibili.com/x/web-interface/popular' \
  -H 'User-Agent: Mozilla/5.0'
```

返回 `data.list[]`，包含：title、owner.name、stat.view/stat.like、rcmd_reason.content 等

#### 3. 知乎热榜（通过浏览器）

```
mcp_chrome_devtools_navigate_page(url="https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50")
```

然后 `evaluate_script` 解析 JSON 返回。

#### 4. 百度热搜

```
mcp_chrome_devtools_navigate_page(url="https://top.baidu.com/board?tab=realtime")
```

然后用 `evaluate_script` 提取 DOM 中的热搜条目（title、hotScore、desc）。

#### 5. web_search 兜底

当上述 API 不可用时，用 `web_search` 搜索各平台热搜关键词获取结果。

## 分析流程

### 流程概览

```
Step 1: 数据采集 → 多平台原始热点数据
Step 2: 数据清洗 → 统一格式、去重、归类
Step 3: 兴趣筛选 → 关键词 / AI 分类过滤
Step 4: 趋势分析 → LLM 深度分析 + 结构化报告
Step 5: 多渠道推送 → 微信 / Telegram / 邮件
```

### 数据分析维度

每次分析输出包含：

1. **热点速览** — 各平台 Top 5~10 热点头条
2. **跨平台热点** — 同时在多个平台出现的新闻（真正的全网热）
3. **领域分布** — AI/科技、社会民生、娱乐、财经等分类统计
4. **热度趋势** — 相比上次采集的变化（升温/降温/新上榜）
5. **AI 深度洞察** — 针对关键热点的背景、影响、趋势预测
6. **用户兴趣匹配** — 与用户关注方向相关的热点

### 输出格式

```markdown
## 🌡️ 热点速览（{时间}）

### 🔥 微博热搜 Top 10
| # | 热词 | 热度 | 热度标签 |
|---|-----|------|---------|
| 1 | {词} | {数值} | 🔥热/💥爆 |

### 📊 知乎热榜 Top 5
| # | 标题 | 热度 |
|---|-----|------|

### 🔗 跨平台热点
- 「{热点名}」同时出现在 {平台列表}

### 📈 领域分布
- 社会民生: {N} 条
- 科技/AI: {N} 条  
- 娱乐: {N} 条
- 财经: {N} 条

### 🧠 AI 深度分析
{大模型分析内容}

### 🔔 特别关注
{与用户兴趣匹配的提醒}
```

## 定时监控（cronjob）

### 创建定时监控任务

```yaml
cronjob:
  action: create
  name: "热点定时监控-早晚"
  schedule: "0 8,12,18 * * *"  # 每天早上8点、中午12点、傍晚6点
  skills: ["hot-trend-monitor"]  # 加载本技能
  prompt: |
    请执行以下步骤：
    1. 采集微博热搜、B站热门、知乎热榜数据
    2. 用 AI 分析今日热点趋势
    3. 生成热点简报
    4. 推送到微信（send_message to telegram or platform）
```

### 预设调度方案

| 场景 | cron 表达式 | 说明 |
|------|-----------|------|
| 早中晚 | `0 8,12,18 * * *` | 早上通勤、午休、下班各一次 |
| 每小时 | `0 * * * *` | 高频监控 |
| 仅工作时间 | `0 9,12,15,18 * * 1-5` | 周一到周五，9-18点 |
| 仅早晚 | `0 8,20 * * *` | 早上和晚上各一次 |

## 配置参考

### 用户兴趣配置文件

在 `~/.hermes/skills/social-media/hot-trend-monitor/references/interests.txt` 中：

```
# 每行一个关注方向，AI 会据此筛选相关热点
AI/大模型
新能源汽车
芯片半导体
教育政策
```

### 关键词过滤器（可选）

在 `~/.hermes/skills/social-media/hot-trend-monitor/references/keywords.txt` 中：

```
# 普通词
AI
# 必须词（带+前缀，必须同时出现）
+大模型
# 排除词（带!前缀，出现则过滤）
!广告
!抽奖
```

## 参考文件

| 文件 | 用途 |
|------|------|
| `references/interests.txt` | 用户兴趣描述，AI 筛选依据 |
| `references/keywords.txt` | 关键词过滤规则（可选） |
| `references/weibo-hotsearch.md` | 微博热搜 API 详情 |
| `references/bilibili-hot.md` | B站热门 API 详情 |
| `references/zhihu-hot.md` | 知乎热榜采集方法 |
| `references/push-templates.md` | 各渠道推送模板格式 |

## 注意事项

1. **微博热搜 API** 是当前最快的采集方式，纯 curl 即可，无需浏览器
2. **B站 API** 返回的数据包含 view/like/favorite 等互动数据，可以用于计算热度
3. **知乎热榜** 建议通过浏览器 API 获取 JSON，比 DOM 解析可靠
4. **采集频率控制**：采集间隔建议 ≥ 5 分钟，避免触发反爬
5. **跨平台去重**：同一个热点新闻在不同平台可能标题不同，建议用 LLM 做语义去重
6. **推送频率控制**：定时推送建议不超过 4-6 次/天，避免信息过载
7. **AI 分析成本**：分析 50 条热点的 token 消耗约 3K~8K，建议控制参与分析的数据量
8. **游客时效**：浏览器方式的游客身份可能过期，如果返回空数据，重新打开平台页面刷新 Cookie

## TrendRadar 借鉴的设计模式

| TrendRadar 特性 | 本技能实现方式 |
|----------------|--------------|
| YAML 配置系统 | Skills reference 文件 + memory |
| 多平台聚合 | Chrome DevTools + curl + web_extract 组合 |
| 关键词匹配 | keywords.txt 配置，用代码或 LLM 做匹配 |
| AI 分类筛选 | 直接用 LLM 对热点做兴趣分类和打分 |
| 热度趋势追踪 | cronjob 数据累计 + 前后对比分析 |
| 推送模式（daily/current/incremental） | cronjob prompt 控制分析范围 |
| MCP 对话分析 | 直接通过自然语言交互（Hermes 本身就是 Agent） |
| 多语言翻译 | LLM 翻译（需要时加 prompt 指令） |
| HTML 报告 | Markdown 输出直接可读 |
| 去重机制 | LLM 语义去重 + 标题近似度匹配 |
