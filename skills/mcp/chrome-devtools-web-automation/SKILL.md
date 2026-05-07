---
name: chrome-devtools-web-automation
description: "End-to-end web automation via Chrome DevTools MCP: login handoff, API response scraping, and platform-specific recipes (Weibo, Xiaohongshu, etc.)"
version: 1.1.0
author: Hermes Agent
tags: [chrome-devtools, mcp, scraping, login, web-automation, network, browser]
related_skills: [native-mcp, browser-login-handoff]
---

# Chrome DevTools Web Automation

Complete lifecycle of automating websites via Chrome DevTools MCP (Model Context Protocol). Covers three phases: **Authentication** (login walls), **Data Extraction** (API response interception), and **Platform Recipes** (site-specific workflows).

## Prerequisites

- Chrome DevTools MCP server configured and running (see `native-mcp` skill)
- `mcp_chrome_devtools_*` tools available

## Phase 1: Authentication — Getting Past Login Walls

Many websites (小红书, Weibo, Twitter/X, Instagram, 知乎, etc.) block content behind login overlays. Use one of these approaches:

### Approach A: Browser Login Handoff (QR Code / SMS)

For interactive login methods (QR scan, SMS code, password entry). Hand off auth to the user via a messaging platform (WeChat, Telegram).

**Sub-steps:**
1. Navigate to the login page or content page
2. Capture the QR code (screenshot or DOM extraction of the QR image URL)
3. Send it to the user via `send_message` (or `MEDIA:` in response text)
4. Wait for them to scan and confirm
5. Verify the page is now logged in (take snapshot — content should now be visible)

**⚠️ Key pitfalls:**
- QR codes expire in 3-5 minutes. Refresh if expired.
- Screenshots may not capture QR codes in headless Chrome. Use `browser_get_images()` to extract the QR image URL directly from the DOM.
- Some sites show CAPTCHAs (e.g., Weibo's NetEase 易盾) during SMS login. QR code login avoids this.

**Site-specific notes:**
| Site | Login method | Notes |
|------|-------------|-------|
| 小红书 | QR code or SMS | Login dialog appears as overlay on main page |
| 微博/Weibo | QR code (preferred) | Screenshot may miss QR code — use DOM extraction |
| 知乎/Zhihu | Phone + SMS code | Ask user for phone number, trigger SMS |
| Twitter/X | Browser cookies | Login via stored session; use `browser-login-handoff` for fresh login |

### Approach B: Cookie / Token Injection

If you have stored cookies or auth tokens, inject them via Chrome DevTools:
```javascript
// Set cookies via DevTools
// (not all MCP implementations expose setCookie — browser-login-handoff covers QR)
```

Detailed instructions: see `references/login-handoff.md` in this skill.

## Phase 2: Data Extraction — API Response Scraping

After authentication (or for login-free data), extract structured data by intercepting API responses.

### Why API Scraping?
- SPAs load data via XHR/fetch — the DOM is polluted by login overlays
- API responses are **structured JSON** — easier to parse than HTML
- No need to render JavaScript-heavy DOM trees

### Workflow

1. **Navigate** to the page URL that contains the target data
2. **Assess** the DOM — if a login overlay blocks the view, ignore it (the API calls still happen underneath)
3. **List network requests:**
   ```
   mcp_chrome_devtools_list_network_requests()
   ```
   Look for: status=200, content-type=application/json, URLs matching keywords (search, list, feed, notes, posts)
4. **Extract response body:**
   ```
   mcp_chrome_devtools_get_network_request(reqid=<ID>, responseFilePath="/tmp/response.json")
   ```
   **Always use `responseFilePath` for responses > 5KB** — inline output truncates.
5. **Process data with Python** — parse JSON, sort, filter, format.

### Key Pitfalls
- **API auth headers:** Set automatically from cookies during navigation. If 401/403, navigate to the site first before making requests.
- **Pagination:** Check `has_more: true` in responses. Use the request body as a template for follow-up requests.
- **Social media descriptions are truncated in search:** Open individual post URLs for full content.

Detailed instructions: see `references/api-response-scraping.md` in this skill.

## Phase 3: Platform-Specific Recipes

### Weibo (微博) — Hot Search & User Lookup

**Hot search via direct API (no login, recommended):**
```bash
curl -s 'https://weibo.com/ajax/side/hotSearch' -H 'User-Agent: Mozilla/5.0 ...' -H 'Referer: https://weibo.com/'
```
This returns the **official ranked 热搜榜** (top ~50 entries) as structured JSON. No authentication needed. Each entry has `word`, `num` (heat score), `rank`, `icon_desc` (new/hot/bursting tags). **This is the preferred method** — faster and cleaner than DOM scraping.

**User profile + posts via m.weibo.cn visitor mode (no login):**
1. Navigate to m.weibo.cn search with username → find user → get UID from URL
2. Use `evaluate_script` + `fetch()` to call `https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page={PAGE}`
3. Browser visitor cookies are auto-assigned — no manual login needed
4. Returns full structured JSON (text, timestamps, like/comment/repost counts, images, location)

See `references/weibo-scraping.md` for complete workflow with pagination and curl examples.

**Desktop hot search page (fallback — partial login):**
```
browser_navigate(url="https://weibo.com/a/hot/realtime")
```
This is a real-time feed (reverse chronological), NOT the ranked list. Login sometimes required.

**Desktop user profile (partial — login-free for basic info):**
Search for user: `https://s.weibo.com/user?q=<username>`
Visible: username, avatar, follower/following counts, bio.
NOT visible: actual posts.

**Note on desktop login:** For desktop Weibo (`weibo.com`), full access requires login. Use the m.weibo.cn visitor approach above to avoid this entirely.

### Xiaohongshu (小红书) — Publishing Notes (登录后)

The creator platform at `https://creator.xiaohongshu.com/publish/publish` lets you publish notes if already logged in.

**Publishing workflow (already logged in):**
1. Navigate to `https://creator.xiaohongshu.com/publish/publish?source=official`
2. Choose **上传图文** (upload image + text) — the standard note format
3. Upload at least one image using the file picker (`mcp_chrome_devtools_upload_file`)
4. Fill in:
   - **Title:** the textbox with placeholder "填写标题会有更多赞哦" (max 64 chars)
   - **Body:** the content textbox (max 1000 chars)
5. Add topic tags by clicking the `话题` button — suggested hashtags appear as a popup
6. Click the `发布` button to publish
7. Success page shows "发布成功" with option to return

**Pitfalls:**
- **Already logged-in required** — if the creator page shows a login wall, use the QR-code handoff (Phase 1) first
- **Image required** — Xiaohongshu notes need at least one image. Use `文字配图` (AI text-to-image) if no image available
- **Character limit** — body text max 1000 chars. Long-form notes via 写长文 mode have their own editor
- **Topic tags** — clicking `话题` opens a popup with suggested hashtags; click any to add it
- **The file picker** uses `mcp_chrome_devtools_upload_file(filePath, uid)` where uid is the `<input type="file">` element or the "选择文件" button
- **Drafts** auto-saved; 草稿箱 count visible in sidebar
- **React-controlled inputs:** Many platform forms use React. For reliable value setting, use the native setter pattern — see `references/react-form-inputs.md`

For full workflow with screenshots and edge cases, see `references/xiaohongshu-publishing.md`.

### Xiaohongshu (小红书) — Explore Feed & Search

**Explore / Trending Feed (no login needed):**
The explore page at `https://www.xiaohongshu.com/explore` loads the recommendation feed without login. Posts show title, author, and like count. Category tabs at top: 推荐, 穿搭, 美食, 彩妆, 影视, 职场, 情感, 家居, 游戏, 旅行, 健身.

**Infinite scroll:** Press `PageDown` to load more posts. 3-column grid layout.

**Infinite scroll & screenshots:** Press `PageDown` to load more posts. Take a screenshot with `mcp_chrome_devtools_take_screenshot(filePath=...)` to visually inspect the feed — useful for showing the user what the current hot content looks like.

**Category tabs visible in feed:**
<recommendations, fashion, food, makeup, movies, career, relationships, home, gaming, travel, fitness>

**No hot search ranking:** Unlike Weibo, Xiaohongshu doesn't have a 热搜榜 — the explore feed IS the trending content. To find true hot/trending content, look at posts with high like counts (visible as numbers next to each post card in the snapshot).

For detailed workflows, snapshot structure, and xsec_token handling, see `references/xiaohongshu-scraping.md` and `references/explore-page-struct.md` in this skill.

**Search via API Interception (login overlay — API calls still fire):**
1. Navigate to search: `https://www.xiaohongshu.com/search_result?keyword=<q>&type=1&sort=general`
2. Login wall appears — ignore it
3. API calls still fire: look for `POST /api/sns/web/v1/search/notes`
4. Request body format: `{"keyword":"...","page":1,"page_size":20,"sort":"general","note_type":0}`
5. Response contains: `id` (post ID), `display_title`, `nickname`, `liked_count`, `collected_count`, `comment_count`, `shared_count`, `xsec_token`
- **Session isolation:** Opening a new page with `isolatedContext` parameter gives a fresh session without existing cookies.

**Weibo user deep analysis — extracting 100+ posts + structured analysis:**
After extracting a user's posts via the m.weibo.cn API (section 2 above), produce a comprehensive analysis:

**Analysis template:**
1. **Profile summary:** UID, screen_name, follower/following counts, bio, verified info, gender, device history, location
2. **Content breakdown** by category (e.g., gaming: 60%, fandom/BL creation: 20%, academic: 10%, life snippets: 10%)
3. **Interaction stats:** highest-liked posts, most-commented, average engagement per post
4. **Language style analysis:** humor markers, recurring expressions, emoji patterns, slang usage
5. **Topic/hashtag frequency:** most-used tags
6. **Posting pattern:** active hours, average post length, photo vs. text ratio
7. **User persona summary:** one-paragraph synthesis combining all dimensions

Process: fetch 100 posts (10 API pages × 10 posts/page via evaluate_script + fetch()), then structure into the template above. Use `{user.screen_name}` and `{user.followers_count}` from the first API response. See `references/weibo-user-analysis.md` for the full analysis recipe.

## References in This Skill

| File | Content |
|------|---------|
| `references/login-handoff.md` | Full browser login handoff workflow (QR/SMS/password for all major Chinese and international sites) |
| `references/api-response-scraping.md` | Complete API response interception and data extraction workflow |
| `references/weibo-scraping.md` | Weibo-specific recipes (hot search via curl API, mobile visitor user lookup, post extraction via browser-session fetch, login requirements for each approach) |
| `references/xiaohongshu-scraping.md` | Xiaohongshu explore feed, category browsing, user profiles, login requirements |
| `references/explore-page-struct.md` | DOM structure reference and sample scraped data from Xiaohongshu explore page |
