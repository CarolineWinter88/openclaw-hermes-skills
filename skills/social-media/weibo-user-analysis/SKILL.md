---
name: weibo-user-analysis
description: "微博用户数据分析：通过 Chrome DevTools 访问 m.weibo.cn 游客模式获取用户微博数据，支持批量拉取、内容分析、用户画像生成"
version: 1.0.0
author: 及时雨
tags: [weibo, 微博, social-media, data-analysis, chrome-devtools]
---

# 微博用户数据分析

## 适用场景

- 获取指定微博用户的公开微博数据
- 分析用户的内容风格、话题偏好、互动数据
- 生成用户画像报告

## 前提条件

- Chrome DevTools MCP 已连接
- macOS / Linux / Windows 均可
- 微博 API 需要游客 Cookie（见下方方法）

## 关键坑点：m.weibo.cn 游客模式

> 微博的 API 需要登录认证（Cookie），但 Chrome DevTools 打开的 m.weibo.cn 移动版支持游客模式访问，且页面中的 JavaScript `fetch()` 调用会携带游客 Cookie，可以作为 API 代理。

### 首次访问：处理访客页面

首次打开 m.weibo.cn 会被重定向到一个访客登录页。需要通过浏览器正常浏览模式进入：

1. 用 `mcp_chrome_devtools_new_page(url="https://m.weibo.cn/")` 打开移动版
2. 页面会自动加载微博内容（如热门推荐），此时已获取游客 Cookie
3. **不要打开 passport.weibo.cn 的登录页**（会被踢出游客模式）
4. 直接从当前页面跳转到搜索 URL

### 步骤

#### 1. 搜索用户

在 m.weibo.cn 上搜索用户（**使用浏览器 navigate，在新标签页直接打开**，不要用 curl）：

```bash
mcp_chrome_devtools_navigate_page(url="https://m.weibo.cn/search?containerid=231522type%3D1%26t%3D10%26q%3D{URL编码的用户名}&luicode=10000011&lfid=102803")
```

等待页面加载后，在综合搜索结果中找到用户条目，然后：
- 点击「用户」标签页筛选出用户结果
- 在用户结果中点击用户名进入用户主页

> **不要直接打开 `passport.weibo.cn` 相关的 URL**，那些是登录页面，会丢失游客模式。

#### 2. 进入用户主页

点击搜索结果中的用户名，进入用户主页。此时 URL 格式为：
```
https://m.weibo.cn/u/{UID}?t=10&...
```

记录 UID（URL 中的数字 ID）。

#### 3. 获取 Cookie

```javascript
document.cookie
```

返回类似：`SUBP=...; MLOGIN=0; _T_WM=...; XSRF-TOKEN=...`

#### 4. 通过 fetch() API 拉取微博数据

使用浏览器中的 `fetch()`（而不是 curl）来调用微博 API，因为浏览器的 fetch 会自动携带游客 Cookie：

```javascript
// 获取用户微博列表
// page=1 返回最近的 10 条，page=N 翻页
const resp = await fetch(
  `https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page={N}`
);
const data = await resp.json();
```

> **为什么不能用 curl？** 游客 Cookie 是浏览器通过访问 m.weibo.cn 页面时由服务器设置的，curl 没有这个 Cookie，直接请求 API 会返回空响应。

#### 5. 批量拉取数据

```javascript
async function fetchWeiboPosts(uid, maxPages = 10) {
  const allPosts = [];
  for (let page = 1; page <= maxPages; page++) {
    const resp = await fetch(
      `https://m.weibo.cn/api/container/getIndex?type=uid&value=${uid}&containerid=107603${uid}&page=${page}`
    );
    const data = await resp.json();
    if (data.ok !== 1) break;
    const cards = data.data?.cards || [];
    for (const card of cards) {
      const m = card.mblog;
      if (m) {
        const text = m.text.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
        allPosts.push({
          time: m.created_at,
          text: text.substring(0, 200),
          reposts: m.reposts_count,
          comments: m.comments_count,
          likes: m.attitudes_count,
          source: m.source || '',
          bid: m.bid,
          pics: m.pic_num || 0,
          isLong: m.isLongText || false
        });
      }
    }
    // page info: check if there are more pages
    const info = data.data?.cardlistInfo || {};
    if (allPosts.length >= 100) break;
  }
  return allPosts;
}
```

#### 6. 获取用户信息

第一条返回数据中包含 `user` 字段：

```javascript
// 从第一条 card 的 mblog.user 中提取：
{
  id: 2271753120,
  screen_name: "江南野外-J",
  description: "前进不一定能够得到，后退注定只能失去。",
  followers_count: "334",
  follow_count: 504,
  statuses_count: 962,
  verified: true,
  verified_reason: "中国图库签约摄影师",
  gender: "m",
  avatar_hd: "https://..."
}
```

每页返回 10 条微博，API 的 `cardlistInfo.total` 表示总微博数。

## 用户画像分析方法

从拉取到的 100 条微博数据中，可以分析以下维度：

### 1. 内容主题分类
- **游戏** — 识别游戏名、抽卡、氪金相关关键词
- **追星/同人** — 识别明星名、CP名、超话参与、联文活动
- **生活记录** — 美食、旅行、运动打卡、家庭日常
- **学术/工作** — 论文、考试、求职相关内容
- **情绪吐槽** — 日常抱怨、碎碎念

### 2. 互动分析
- 平均点赞数 / 评论数 / 转发数
- 互动最高的帖子类型
- 互动最低的帖子类型

### 3. 时间分析
- 发博频率（日均/周均）
- 活跃时段（深夜/白天/早晚）
- 设备变化轨迹

### 4. 语言风格
- 口语化程度（emoji 使用频率、网络用语）
- 原创 vs 转发比例
- 是否带图/视频

## 输出模板

```
# 「{用户名}」微博深度分析报告

## 基础档案
| 项目 | 内容 |
|------|------|
| UID | {uid} |
| 关注/粉丝 | {follow_count} / {followers_count} |
| 认证 | {verified_reason} |
| 简介 | {description} |
| 微博总数 | {statuses_count} |

## 内容维度分析
### 1️⃣ {主要主题1}（约 XX% 内容）
...
### 2️⃣ {主要主题2}（约 XX% 内容）
...

## 互动数据
- 最高赞：{post}（{likes}赞）
- 平均互动：{avg}
- 带图比例：{pic_ratio}%

## 用户画像总结
...
```

## 注意事项

1. **游客模式有时效** — 游客 Cookie 可能过期，如果 fetch 返回空，刷新 m.weibo.cn 页面获取新 Cookie
2. **每页 10 条** — 10 页 ≈ 100 条，足够分析
3. **图文混排清洗** — mblog.text 是 HTML，需用正则 `<[^>]+>` 去掉标签
4. **emoji 保留** — 清洗时只去 HTML 标签，保留文字 emoji 文本
5. **访客限制** — 某些用户设置隐私保护可能无法看到全部内容
6. **反爬限制** — 频繁翻页可能触发验证，建议每秒不超过 2 次请求
7. **API 返回的 total 是总微博数** — 注：page 参数从 1 开始，不是 0
8. **游客模式会跳转** — 如果用 `mcp_chrome_devtools_new_page` 打开 m.weibo.cn 重定向到 `passport.weibo.cn`，用 `isolatedContext` 参数创建新上下文，或者先打开 `m.weibo.cn/` 让页面加载热门内容，再从当前页导航到搜索 URL
9. **API 返回空？** — 浏览器内的 fetch() 依赖页面建立的游客 Cookie。如果刚打开页面就调用 API 可能 Cookie 还没设置好。等 2-3 秒再 fetch，或先浏览一下页面再调用

## 完整分析报告模板

```markdown
# 🔍 「{用户名}」微博深度分析报告

## 👤 基础档案
| 项目 | 内容 |
|------|------|
| **UID** | {uid} |
| **关注 / 粉丝** | {follow_count} 关注 / {followers_count} 粉丝 |
| **认证** | {verified_reason} |
| **简介** | {description} |
| **微博总数** | {statuses_count} 条 |
| **发博设备** | iPhone / Android（统计来源字段） |
| **所在地推断** | 根据位置标签判断 |

---

## 📊 内容维度分析

### 1️⃣ {主要主题1}（约 XX% 内容）
关键发现 + 代表性原话引用

### 2️⃣ {主要主题2}（约 XX% 内容）
...

### 3️⃣ {主要主题3}（约 XX% 内容）
...

---

## 🧬 语言风格特征

| 特征 | 表现 |
|------|------|
| **自嘲幽默** | 例子 |
| **夸张表达** | 例子 |
| **碎碎念** | 例子 |
| **追星/同人** | 例子 |

---

## 📈 互动数据
- **最高赞**：{内容}（{赞数}赞）
- **最高评论**：{内容}（{评论数}评论）
- **带图比例**：XX%
- **转发比例**：XX%

## 🧬 用户画像总结

> {一句话总结}
>
> {详细描述，包括身份推测 + 内容定位 + 微博使用习惯}
```

