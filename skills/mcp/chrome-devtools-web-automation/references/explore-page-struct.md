# Xiaohongshu Explore Page Structure (Session Capture)

DOM structure pattern for the Xiaohongshu recommendation feed at `https://www.xiaohongshu.com/explore`.

## DOM Pattern

Each post in the explore feed follows this accessibility tree pattern:
```
link (post title, clickable) → goes to /explore/NOTE_ID?xsec_token=...
  StaticText: "Post Title Text"
link (author name, clickable) → goes to /user/profile/USER_ID
  StaticText: "Author Name"
StaticText: "LikeCount" (number)
```

## Parsing Tip

1. Find all `<link>` elements with URLs matching `/explore/...` — these are post titles
2. For each post link, the following siblings: author link → author name → like count
3. Like count is the next StaticText sibling after the author name

## xsec_token Pattern

- Typically starts with `AB` + 40-60 alphanumeric characters
- Session-bound — will not work in a different browsing context
- Multiple posts on the same session may share a token prefix

## Sample Scraped Data (2026-05-01)

| Title | Author | Likes |
|-------|--------|-------|
| 坐地铁跨省！苏州两日特种兵旅游 | 小志在旅居 | 1012 |
| OpenCode的作者表示DeepSeek便宜的离谱 | Lixx | 834 |
| 299刀的Macmini Neo会是苹果史上最畅销电脑 | 数码元宇宙 | 289 |

## Scroll Pattern

- One `chrome_devtools_press_key(key="PageDown")` loads ~1 viewport's worth
- 3-column grid layout
- Each column fills independently — scroll distance depends on viewport height
