# Xiaohongshu (小红书 / RED) Content Retrieval

Retrieve data from Xiaohongshu — explore/trending feed, category posts, user profiles — using Chrome DevTools MCP browser tools.

## Key URLs

| URL | Description | Login Required? |
|-----|-------------|:--------------:|
| `https://www.xiaohongshu.com/explore` | Explore/Discover feed | **No** (public) |
| `https://www.xiaohongshu.com/user/profile/USER_ID` | User profile | No for basic info, **Yes** for posts |
| `https://www.xiaohongshu.com/explore/NOTE_ID` | Single post detail | **No** |

## Workflows

### 1. Trending Feed (Login-Free)

```python
chrome_devtools_new_page(url="https://www.xiaohongshu.com/explore")
chrome_devtools_select_page(pageId=N)
snapshot = chrome_devtools_take_snapshot(verbose=False)
```

**Snapshot structure** — each post is a `<link>` with title + author link + like count as sibling StaticText elements.

**Category tabs** (top of page): 推荐 (default), 穿搭, 美食, 彩妆, 影视, 职场, 情感, 家居, 游戏, 旅行, 健身. Rendered as StaticText, not `<a>` links — use `click(ref)` with the correct UID.

### 2. Load More Content

```python
chrome_devtools_press_key(key="PageDown")
# One press = ~1 viewport of new posts. Loads in 3-column grid.
```

### 3. Single Post Detail

```python
chrome_devtools_click(ref="uid_of_post_link")
snapshot = chrome_devtools_take_snapshot(verbose=True)
```

### 4. User Profile (Login-Free Basic Info)

```python
chrome_devtools_navigate(url=f"https://www.xiaohongshu.com/user/profile/{user_id}")
```

## Pitfalls

- **xsec_token anti-scraping:** Every post URL has a short-lived, session-bound `xsec_token`. Tokens cannot be reused across sessions.
- **Like count format:** Raw numbers (<1K) or Chinese shorthand (>10K, e.g., "1.2万").
- **No hot search ranking:** Unlike Weibo, Xiaohongshu doesn't have a 热搜榜 — the explore feed IS the trending content.
- **Session persistence:** Cookies retained across the Chrome DevTools session.
