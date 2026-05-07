# Weibo (微博) Content Retrieval Recipes

Retrieve Weibo data — hot search trends, user profiles, and user posts — using browser tools, direct API calls, and Chrome DevTools web automation.

## Key URLs

| URL | Content | Login Required? |
|-----|---------|:--------------:|
| `https://weibo.com/ajax/side/hotSearch` | Official ranked hot search (API) | **No** (public curl) |
| `https://m.weibo.cn/search?containerid=...` | Search / user lookup (mobile visitor) | **No** (visitor mode) |
| `https://m.weibo.cn/u/{UID}` | User profile + posts (mobile) | Visitor session (cookie) |
| `https://weibo.com/a/hot/realtime` | Real-time hot topics feed | **No** (public) |
| `https://s.weibo.com/user?q=USERNAME` | Search users by name | Partial (basic profile) |
| `https://s.weibo.com/top/summary` | Official ranked hot search (page) | **Yes** |
| `https://weibo.com/u/USER_ID` | User profile + posts (desktop) | **Yes** (desktop login) |

## Workflows

### 1. Hot Search / Trending Topics — Ranked 热搜榜 (no login, recommended)

Use the internal API directly via curl — returns the **official ranked** hot search list, same as what's shown on weibo.com:

```bash
curl -s 'https://weibo.com/ajax/side/hotSearch' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 ...' \
  -H 'Referer: https://weibo.com/'
```

Response structure (`data.realtime`):
- `word` — topic text
- `rank` — rank position (0-based, but entries are ordered)
- `num` — heat score number
- `icon_desc` — tag like "新", "热", "火热", "沸", "爆"
- `category` — category string

**Pitfall:** Only the first 50 entries are returned per call. No pagination available via this endpoint.

### 2. User Profile + Posts — via m.weibo.cn Visitor Mode (recommended)

The mobile site `m.weibo.cn` has a **visitor mode** that lets you browse user profiles and posts without a full login. No separate login step needed — just navigate and the browser auto-assigns a visitor session.

#### Step A: Find the user

Navigate to a search URL containing the username:
```
https://m.weibo.cn/search?containerid=231522type%3D1%26t%3D10%26q%3D{URL_ENCODED_USERNAME}
```

Then click the "用户" tab to filter to user results. The user card shows: screen name, bio, follower count.

**OR** navigate directly to the user's mobile profile if you know the UID:
```
https://m.weibo.cn/u/{UID}
```

#### Step B: Get visitor cookies

Extract the auto-assigned visitor cookies via:
```javascript
// evaluate_script(() => document.cookie)
// Returns something like: "SUBP=...; MLOGIN=0; _T_WM=...; XSRF-TOKEN=..."
```

These cookies are used by the browser for all API calls to weibo.cn.

#### Step C: Fetch full post data via browser-session API call

Use `evaluate_script` with `fetch()` to call Weibo's internal API — this reuses the browser's cookies automatically:

```javascript
// evaluate_script(`
//   const resp = await fetch('https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page={PAGE}');
//   const data = await resp.json();
//   return JSON.stringify(data);
// `)
```

API response fields (`data.cards[].mblog`):
| Field | Description |
|-------|-------------|
| `created_at` | Timestamp (e.g. "Fri Mar 27 09:43:45 +0800 2026") |
| `text` | Post content (HTML) |
| `source` | Client source (e.g. "iPhone客户端") |
| `reposts_count` | Repost count |
| `comments_count` | Comment count |
| `attitudes_count` | Like count |
| `pic_ids[]` | Image IDs |
| `bid` | Short URL ID (for `https://m.weibo.cn/status/{bid}`) |
| `id` | Numeric post ID |
| `region_name` | Location string (e.g. "发布于 上海") |
| `user.screen_name` | User's display name |
| `user.verified` | Boolean, verified account |
| `user.verified_reason` | Verification reason |
| `user.followers_count` | Followers count |
| `user.follow_count` | Following count |
| `user.statuses_count` | Total post count |

**Pagination:** API parameter `page=1` returns 10-12 posts per page. Total count is in `data.cardlistInfo.total`. Loop pages 1 through ceil(total/10) to get all posts.

**Full example (getting 100 posts via browser context):**
```javascript
async () => {
  const allCards = [];
  for (let page = 1; page <= 10; page++) {
    const resp = await fetch(`https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page=${page}`);
    const data = await resp.json();
    if (data.ok === 1 && data.data?.cards) {
      for (const card of data.data.cards) {
        const m = card.mblog;
        if (m) allCards.push({ time: m.created_at, text: m.text, ... });
      }
    }
  }
  return JSON.stringify(allCards);
}
```

#### Step D: Also available via curl (with visitor cookies)

After extracting cookies from the browser session, the same API works via curl:
```bash
curl -s 'https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page=1' \
  -H 'User-Agent: Mozilla/5.0 ...' \
  -H 'Referer: https://m.weibo.cn/u/{UID}' \
  -H 'Cookie: SUBP=...; _T_WM=...; XSRF-TOKEN=...'
```

### 3. User Profile (partially login-free — desktop site)

```python
browser_navigate(url=f"https://s.weibo.com/user?q={username}")
```

Visible w/o login: username, avatar, follower/following counts, engagement count, bio.
NOT visible: actual posts (shows "前方有点拥堵").

### 4. User Posts (via desktop login — heavier approach)

Use login handoff (`references/login-handoff.md`) first, then navigate to `https://weibo.com/u/{USER_ID}`.

**Preferred approach:** Use the m.weibo.cn visitor method above instead — no login needed.

## User Info from API

The `user` object within any `mblog` response contains complete profile data:
- `id` — numeric UID
- `screen_name` — display name
- `description` — bio
- `verified` / `verified_reason` — verification
- `followers_count` / `follow_count` — follower/following counts
- `statuses_count` — total post count
- `gender` — "m" / "f"
- `profile_url` — link to profile page

## Pitfalls

- **Desktop login is not required for mobile visitor API** — the m.weibo.cn visitor approach works and gives structured JSON data.
- **Curl without browser cookies fails** — the Weibo API requires visitor cookies (SUBP, _T_WM, XSRF-TOKEN). Always extract from browser session first, or use evaluate_script + fetch() which reuses browser cookies.
- **API rate limiting** — fetching 10+ pages sequentially may trigger rate limits if done too fast. Add small delays between pages.
- **Chinese usernames with special chars** — `-`, `·`, `.` are auto-handled. URL-encode any special characters.
- **UID discovery:** When searching for a user on m.weibo.cn and clicking the user tab, the user card's profile link (visible in snapshot) contains the UID like `https://m.weibo.cn/u/2271753120`. Alternatively, click the user name and the URL changes to the profile page with the UID.
- **HTML in text field:** The `text` field contains HTML tags (`<a>`, `<span>`, `<img>`). Strip with regex `/<[^>]+>/g` before displaying.
- **Official ranked list via curl** (`/ajax/side/hotSearch`) works without any authentication — no cookies needed. This is the preferred way to get 热搜榜.
- **Session isolation:** Opening a new page with `isolatedContext` parameter gives a fresh session without existing cookies.
