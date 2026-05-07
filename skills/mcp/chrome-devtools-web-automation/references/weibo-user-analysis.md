# Weibo User Deep Analysis

Extract and analyze a Weibo user's content — posts, behavior patterns, interests, and persona — using m.weibo.cn visitor mode + browser API calls.

## Workflow

### Step 1: Find the User's UID

Navigate to the mobile Weibo search:

```
mcp_chrome_devtools_new_page(url="https://m.weibo.cn/search?containerid=231522type%3D1%26t%3D10%26q%3D{URL_ENCODED_USERNAME}")
```

Then click the "用户" tab. The user card shows:
- Profile summary (screen_name, bio, follower count)
- UID is in the profile URL: `https://m.weibo.cn/u/{UID}`

Click the user name to enter their profile page.

### Step 2: Fetch Posts via API

Use the browser's visitor session to call Weibo's internal API:

```
mcp_chrome_devtools_evaluate_script(function="async () => {
  const allCards = [];
  for (let page = 1; page <= 10; page++) {
    const resp = await fetch('https://m.weibo.cn/api/container/getIndex?type=uid&value={UID}&containerid=107603{UID}&page=' + page);
    const data = await resp.json();
    if (data.ok === 1 && data.data && data.data.cards) {
      for (const card of data.data.cards) {
        const m = card.mblog;
        if (m) {
          const text = m.text.replace(/<[^>]+>/g, '').replace(/\\s+/g, ' ').trim();
          allCards.push({
            time: m.created_at,
            text: text.substring(0, 200),
            reposts: m.reposts_count,
            comments: m.comments_count,
            likes: m.attitudes_count,
            source: m.source || '',
            bid: m.bid,
            pics: m.pic_num || 0
          });
        }
      }
    }
  }
  return JSON.stringify(allCards.slice(0, 100));
}")
```

**Key API fields from `data.cards[].mblog`:**
| Field | Type | Example |
|-------|------|---------|
| `created_at` | string | "Fri Mar 27 09:43:45 +0800 2026" |
| `text` | string (HTML) | Strip tags before displaying |
| `source` | string | "iPhone客户端" |
| `reposts_count` | int | 0 |
| `comments_count` | int | 3 |
| `attitudes_count` | int | 1 |
| `pic_num` | int | 1 (number of images) |
| `region_name` | string | "发布于 上海" |
| `isLongText` | bool | True if more text was truncated |

**User info** (from any mblog's `.user` object):
| Field | Description |
|-------|-------------|
| `id` | Numeric UID |
| `screen_name` | Display name |
| `description` | Bio |
| `verified` / `verified_reason` | Verification status |
| `followers_count` | Follower count |
| `follow_count` | Following count |
| `statuses_count` | Total post count |
| `gender` | "m" or "f" |
| `cover_image_phone` | Cover photo URL |
| `avatar_hd` | Avatar URL |

### Step 3: Structured Analysis

After collecting 100 posts, produce this analysis:

#### 3a. Profile Summary
```
UID: {uid}
Screen Name: {screen_name}
Following / Followers: {follow_count} / {followers_count}
Bio: {description}
Verification: {verified_reason}
Posts: {statuses_count} total
Device History: {unique sources detected, e.g., "HUAWEI P20 → Sony Xperia 5 II → iPhone"}
Location: {inferred from region_name occurrences}
```

#### 3b. Content Category Breakdown

Classify each post into categories and compute percentages:

Common categories for Chinese Weibo users:
- **Gaming:** 代号鸢, 恋与深空, 燕云十六声, 剑网3, 金铲铲, 抽卡/gacha talk
- **Fandom / BL Creation:** 188男团, 职业替身, 同人创作, fan events, character birthdays
- **Academic / Work:** 论文/thesis, 毕设, 春招, 项目 deadline
- **Life / Daily:** 美食, 运动打卡, 旅游, 生活碎片
- **Entertainment:** 电视剧 (江湖夜雨十年灯), 追星 (肖战), 电影
- **Tech / AI:** deep learning, tokens, AI tools, coding
- **Random / Shitposting:** short exclamation posts, 转发微博

#### 3c. Interaction Analysis

- **Highest-liked posts** (top 3-5): content + like count
- **Most-commented posts**: content + comment count
- **Average engagement per post**: likes, comments, reposts
- **Photo ratio**: % of posts containing images/videos

#### 3d. Language Style Analysis

Characterize the user's voice:
- Humor/self-deprecation markers: "一坨big shit", "我嘞个去", "服了"
- Emoji usage: common emojis used
- Exaggeration: "啊啊啊啊啊啊啊啊啊啊啊"
- Recurring phrases / patterns
- Use of slang, internet memes

#### 3e. Topic / Hashtag Frequency

Most-used tags (from #topic mentions in text):
e.g., #带娃日常#, #生活碎片#, #运动打卡#, #萌娃养成记#

#### 3f. Behavioral Patterns

- **Active hours:** Look at `created_at` timestamps for time-of-day clustering
- **Posting frequency:** Average posts per week/month
- **Device preference:** From `source` field (iPhone, Android, web)

#### 3g. User Persona Synthesis

One-paragraph summary combining all dimensions. Example:

> "在读研究生（即将毕业）+ 二次元/游戏深度爱好者 + BL同人创作者 + AI技术背景。微博是情绪树洞、游戏吐槽地、同人宣发渠道。语言风格生动有梗，热衷抽卡手游又忍不住氪金。关注数远大于粉丝数，属于内容消费型快乐吃瓜博主。"

## Data Cleaning

- **HTML in text:** Always strip `<[^>]+>` before analysis
- **转发微博:** "转发微博" posts are reposts with no original content — tag them separately
- **Unicode escapes:** Emoticons come as `<img alt="[耶]" src="...">` — extract the `alt` text
- **Long text truncation:** `isLongText: true` means the post was truncated; open `https://m.weibo.cn/status/{bid}` for full content

## Presenting Results

Format the analysis in a clear markdown table + blocks. Use emoji headers for visual organization. Include a "🧬 用户画像总结" section at the end with the 1-paragraph synthesis.

## Pitfalls

- **Rate limiting:** Fetching 10+ pages too quickly may trigger Weibo's rate limits. The evaluate_script approach (all fetches in one call) is safer than sequential curl calls.
- **User not found:** Not all users appear in m.weibo.cn search. Try searching their display name exactly, or look up their UID from another source.
- **Private/Protected accounts:** These users' posts won't be returned by the API.
- **Deleted/Deactivated accounts:** The API returns empty or error responses.
- **HTML in source field:** The `source` field is plain text, not HTML.
