# 知乎热榜采集

## 方式一：API 直取（推荐，游客可访问）

```bash
curl -s 'https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36' \
  -H 'Referer: https://www.zhihu.com/hot'
```

### 返回数据格式

```json
{
  "data": [
    {
      "target": {
        "id": 123456789,
        "title": "问题标题",
        "type": "question",
        "excerpt": "问题描述摘要",
        "answer_count": 1234,
        "follower_count": 5678
      },
      "detail_text": "热度标签"  // 如 "2000 万热度"
    }
  ]
}
```

### 关键字段

| 字段 | 说明 |
|------|------|
| `target.title` | 问题标题（核心内容） |
| `target.answer_count` | 回答数 |
| `target.follower_count` | 关注数 |
| `target.excerpt` | 问题描述 |
| `detail_text` | 热度值显示文本 |

### 方式二：Chrome DevTools（兜底）

```javascript
mcp_chrome_devtools_navigate_page(url="https://www.zhihu.com/hot")
// 等页面加载后
const hotList = document.querySelectorAll('.HotList-item');
// 或通过 API 拦截获取
```

### 已知失效场景

- **2026年5月实测**：API `https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50` 返回空 `data`（`{"data": []}`），即使用完整 UA 和 Referer。这是服务器端限制，未返回错误码但无数据。
- 如果 API 返回空数据，降级方案：
  1. 通过 Chrome DevTools 直接打开 `https://www.zhihu.com/hot` 页面，用 `evaluate_script` 解析 DOM
  2. 或用 `web_search` 搜索「知乎热榜 今日」获取二手汇总
  3. 但需标注数据源降级

### 注意事项

- limit 最大可设为 50，更多条目需翻页
- 不同分类（科学/娱乐/财经等）热榜可通过更换 URL 获取：
  - 综合：`/total`
  - 科学：`/science`
  - 数码：`/digital`
  - 财经：`/finance`
  - 影视：`/film`
  - 校园：`/school`
- API 返回的数据不含交互热度数值（如点赞数），只有 `detail_text` 作为热度参考
