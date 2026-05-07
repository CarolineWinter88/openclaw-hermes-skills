# Xiaohongshu (小红书) Note Publishing Workflow

Publish image+text notes on Xiaohongshu via the Creator Platform, using Chrome DevTools MCP.

## Prerequisites

- Already logged into Xiaohongshu on Chrome (session cookies stored)
- The creator platform URL: `https://creator.xiaohongshu.com/publish/publish`
- At least one image file to upload

## Step-by-Step

### 1. Navigate to Creator Platform

```
mcp_chrome_devtools_new_page(url="https://creator.xiaohongshu.com/publish/publish?source=official")
```

If not logged in, the page may redirect to a login wall. Use the QR code login handoff (see `login-handoff.md` in this skill).

When logged in, the sidebar shows your avatar/name (e.g., "小红薯67B670F1") and tabs:
- 上传视频 (upload video)
- 上传图文 (upload image + text)
- 写长文 (write long-form article)
- 草稿箱(N) (drafts)

### 2. Choose Publishing Mode

**Standard note:** Click "上传图文" (the second occurrence in the sidebar — index 17_16 or similar).

The page switches to a file upload area with options:
- "选择文件" (choose file) — a hidden `<input type="file">`
- "上传图片" (upload image) button
- "文字配图" (text-to-image) — AI generates an image from text
- Accepted formats: PNG, JPG, JPEG, WEBP; max 32MB per image

### 3. Upload Image

Using the file picker:

```
mcp_chrome_devtools_upload_file(filePath="/path/to/image.png", uid="uid_of_选择文件_button")
```

The UID must point to the "选择文件" button element from the snapshot. After upload, the image appears in the editor (shown as "1/18" — first of up to 18 images).

### 4. Fill Title

The title textbox has placeholder "填写标题会有更多赞哦". Max 64 characters.

```
mcp_chrome_devtools_fill(uid="uid_of_title_input", value="Your Post Title")
```

### 5. Fill Body Text

The body textbox (max 1000 characters). Use plain text with emojis — line breaks are preserved.

```
mcp_chrome_devtools_fill(uid="uid_of_body_textbox", value="Your post content here...")
```

If the fill doesn't work (textarea might have a `inputmode=none` attribute), use JavaScript to set the value:

```
mcp_chrome_devtools_evaluate_script(function="() => { 
  const ta = document.querySelector('textarea');
  // ... find the right textarea and set its value + dispatch input event
}")
```

### 6. Add Topic Tags (Optional)

Click the "话题" button near the text editor. A popup appears with suggested hashtags based on content. Click any tag to add it to the post.

### 7. Configure Settings

Available settings (below the editor):
- 加入合集 (add to collection)
- 原创声明 (originality declaration)
- 添加地点 (add location)
- 允许合拍 (allow duet) — default ON
- 允许正文复制 (allow text copy) — default ON
- 公开可见 (public) — default
- 定时发布 (scheduled publish)

### 8. Publish

Click the "发布" button. A success page appears:
- URL changes to `https://creator.xiaohongshu.com/publish/success`
- Shows "发布成功" (publish successful)
- Auto-redirects back to publish page after a few seconds

## Image Requirements

| Parameter | Requirement |
|-----------|-------------|
| Formats | PNG, JPG, JPEG, WEBP |
| Max size | 32MB per image |
| Recommended | 3:4 aspect ratio, ≥720×960px |
| High-res | ≥1280px width recommended for clarity |
| Not supported | GIF, Live Photos, converted Live Photos |

## Cover Selection

When multiple images are uploaded, the first one becomes the cover by default. Use "获取封面建议" to get AI cover suggestions.

## Edge Cases

- **Long text posts:** For articles >1000 chars, use "写长文" mode instead of "上传图文". The long-form editor has its own interface with "新的创作" button, a title field (64 char limit), and a rich text editor. However, the "写长文" publisher interface may not show a direct "发布" button — the "上传图文" mode is more reliable.
- **No image available:** Click "文字配图" (text-to-image) on the upload page. AI generates an image from your text description.
- **Upload from draft:** Click "草稿箱" in the sidebar, then select a draft to edit and publish.
- **Session timeout:** If the publish button doesn't appear or API calls fail, the session may have expired. Re-login via QR code.
