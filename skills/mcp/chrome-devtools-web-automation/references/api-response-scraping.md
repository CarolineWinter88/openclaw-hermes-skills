# API Response Scraping via Chrome DevTools Network Panel

Extract structured data from SPA websites by intercepting their underlying API calls. Works even when the DOM is blocked by login overlays.

## When to Use

- Site loads data via XHR/fetch (most SPAs: 小红书, Twitter, Instagram, B站, 知乎, 抖音)
- You need **structured JSON data**, not rendered DOM text
- You need to save/intercept **large API responses** (use `responseFilePath`)

**Don't use for:** Static HTML pages (use snapshot + DOM parsing instead).

## Prerequisites

- Chrome DevTools MCP connected (`native-mcp` skill)
- `mcp_chrome_devtools_*` tools available

## Workflow

### Step 1: Navigate to the target page

```bash
mcp_chrome_devtools_navigate_page(type="url", url="https://example.com/search?keyword=...")
```

### Step 2: Assess the DOM
```bash
mcp_chrome_devtools_take_snapshot()
```
If a login overlay blocks the DOM, proceed — API calls still happen underneath.

### Step 3: Find the API calls
```bash
mcp_chrome_devtools_list_network_requests()
```
Look for: status=200, content-type=application/json, keyword-matching URL paths (search, list, feed, notes, posts).

### Step 4: Extract the response body
```bash
mcp_chrome_devtools_get_network_request(
  reqid=<ID>,
  responseFilePath="/tmp/response.json"
)
```
**Always use `responseFilePath` for responses > 5KB** — inline output truncates.

### Step 5: Process the JSON data
```python
import json
with open('/tmp/response.json') as f:
    data = json.load(f)
items = data.get('data', {}).get('items', [])
sorted_items = sorted(items, key=lambda i: int(i.get(...).get('liked_count', '0')), reverse=True)[:10]
```

### Step 6 (optional): Get full post content
Open individual post URLs for full text/image content. Some sites (小红书) serve posts as images rather than text.

## Pitfalls

- **Large responses:** Always use `responseFilePath` for reliable extraction
- **Auth headers:** Set automatically from cookies during navigation. If 401/403, navigate to the site first.
- **Pagination:** Check for `has_more: true`. Use the intercepted request body as a template for next-page requests.
- **Redirects:** After redirects, cookies/headers may differ from the initial page load. Check the redirected URL.

## Real Example: Xiaohongshu Search

1. Navigate: `https://www.xiaohongshu.com/search_result?keyword=test&type=1&sort=general`
2. Login wall blocks DOM → ignore
3. `list_network_requests` → `POST /api/sns/web/v1/search/notes` status=200
4. `get_network_request(reqid=359, responseFilePath="/tmp/result.json")` → 22 items
5. Parsed: title, author, likes, collects, comments, `xsec_token`, `id`

Request body:
```json
{"keyword":"test","page":1,"page_size":20,"sort":"general","note_type":0}
```

Post URL: `https://www.xiaohongshu.com/explore/{id}?xsec_token={token}`
