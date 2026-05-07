# B站热门采集

## 方式一：公开 API（推荐，无需登录）

```bash
curl -s 'https://api.bilibili.com/x/web-interface/popular' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
```

### 返回数据格式

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "list": [
      {
        "aid": 12345678,
        "title": "视频标题",
        "owner": {
          "mid": 123,
          "name": "UP主名",
          "face": "https://..."
        },
        "stat": {
          "view": 100000,
          "like": 5000,
          "coin": 2000,
          "favorite": 3000,
          "share": 800,
          "reply": 1500
        },
        "rcmd_reason": {
          "content": "推荐理由"  // 如 "近期热门"、"编辑推荐"
        },
        "tname": "视频分区"  // 如 "游戏"、"科技"、"搞笑"
      }
    ]
  }
}
```

### 方式二：B站热搜接口（获取热搜词）

```bash
curl -s 'https://api.bilibili.com/x/web-interface/search/square?limit=50' \
  -H 'User-Agent: Mozilla/5.0'
```

返回 `data.trending.list[]`，每项包含 `keyword` 和 `icon`（热搜标签）。

### 方式三：web_extract（兜底）

```
web_extract(urls=["https://www.bilibili.com/v/popular/rank/all"])
```

### 数据分析要点

- `stat.view` 播放量是核心热度指标
- `rcmd_reason.content` 包含推荐标签，如"近期热门""编辑推荐"
- `tname` 是分区分类，可用于按领域统计
- B站热门推荐算法偏向综合质量（播放+点赞+投币+收藏的综合评分）
