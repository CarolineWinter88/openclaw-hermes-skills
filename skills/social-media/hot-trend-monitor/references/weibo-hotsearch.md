# 微博热搜采集

## 方式一：curl API（推荐，无需登录）

```bash
curl -s 'https://weibo.com/ajax/side/hotSearch' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36' \
  -H 'Referer: https://weibo.com/'
```

### 返回数据格式

```json
{
  "ok": 1,
  "data": {
    "realtime": [
      {
        "word": "热搜词",
        "raw_hot": 12345678,
        "rank": 1,
        "icon_desc": "热",   // 热/沸/新/爆/空
        "flag": 0,            // 话题分类
        "topic_ad": false     // 是否广告
      }
    ],
    "hotgov": { /* 政务类热搜（有时无） */ },
    "mid": "推荐mid",
    "title": "微博热搜"
  }
}
```

### icon_desc 标签含义

| 标签 | 含义 | 特征 |
|------|------|------|
| `热` | 普通热门 | 基础热度值达线 |
| `沸` | 热议中 | 讨论量大、评论多 |
| `爆` | 爆炸性 | 极短时间内飙升 |
| `新` | 新上榜 | 刚进入热搜榜 |
| 空 | - | 无特殊标签 |

### flag 分类值（部分）

| flag 值 | 大致分类 |
|---------|---------|
| 0 | 综合/热点 |
| 1 | 社会 |
| 2 | 娱乐 |
| 3 | 体育 |
| 4 | 财经 |
| 5 | 科技 |
| 6 | 教育 |
| 7 | 健康 |
| 8 | 军事 |
| 9 | 政务 |

### 方式二：m.weibo.cn 游客模式（备用）

如果方式一失败（被反爬拦截），使用 Chrome DevTools：

```javascript
// 1. 打开移动版微博
mcp_chrome_devtools_navigate_page(url="https://m.weibo.cn/")

// 2. 等 2 秒让 Cookie 建立

// 3. 获取热搜
const resp = await fetch('https://m.weibo.cn/api/container/getIndex?containerid=106003');
const data = await resp.json();
```

### 注意事项

- `raw_hot` 是归一化的热度值，不是实时精确搜索量
- 热搜榜约每 2-5 分钟更新一次
- 每天 10:00-22:00 是热搜最活跃时段
- 广告条目（`topic_ad: true`）建议过滤
- 方式一有时会被限流，如果返回空或 403，等 1 分钟重试
