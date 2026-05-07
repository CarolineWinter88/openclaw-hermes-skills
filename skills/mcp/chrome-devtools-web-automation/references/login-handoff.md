# Browser Login Handoff via Messaging

When a website blocks content behind an interactive login wall (QR code scan, SMS verification code, password), use this workflow to hand off the authentication step to the user via a messaging platform.

## When to Use

- Website DOM is blocked by a login overlay (小红书, 微博, 知乎, Twitter, Instagram, etc.)
- Login is interactive (QR, SMS, password)
- You have a messaging platform connected (WeChat, Telegram, etc.)

**Don't use when:** API token/cookie injection works, or stored cookies already authenticate.

## Workflow

### Step 1: Navigate to the login/content page

```bash
mcp_chrome_devtools_navigate_page(type="url", url="https://example.com")
```

### Step 2: Capture the login interface

**Method A: Screenshot** — `mcp_chrome_devtools_take_screenshot()`
**Method B: DOM extraction** — for QR codes that don't render in headless screenshots:
```bash
mcp_chrome_devtools_evaluate_script(
  function="document.querySelector('img[alt*=\\\"二维码\\\" i], img[alt*=\\\"QR\\\" i], img[class*=\\\"qr\\\" i]')?.src || document.querySelector('.qr-code img')?.src"
)
```
Then download: `curl -s -o /tmp/login_qr.png "<url>"`

### Step 3: Send to user

Include `MEDIA:/tmp/login_qr.png` in your response text (system sends it as a native image). Or use `send_message` with `MEDIA:` syntax.

### Step 4: Wait for user to scan/respond

### Step 5: Verify login
```bash
mcp_chrome_devtools_take_snapshot()
```

## QR Code Alternative: SMS Verification

Some sites support phone + SMS code login:
1. Switch to "验证码登录" tab
2. Fill the user's phone number
3. Click "获取验证码" — ask user for the code
4. Enter the code and submit

**⚠️ Headless browsers may be rate-limited by SMS gateways.** Prefer QR code scanning.

## Site-Specific Login Notes

| Site | Preferred Method | Pitfalls |
|------|-----------------|----------|
| 小红书 (Xiaohongshu) | QR code or phone+SMS | QR code or SMS tab available |
| 微博 (Weibo) | QR code (DOM extraction) | Screenshots miss QR; NetEase CAPTCHA on SMS; WeChat login button available |
| 知乎 (Zhihu) | Phone + SMS code | Ask user for phone number first |
| mp.weixin.qq.com | QR code (browser_vision or browser_get_images) | Session expires after ~30min idle; Chrome must start with `--user-data-dir=/tmp/chrome-mp-profile` |

## Pitfalls

- **QR code expires in 3-5 min** — refresh if timed out
- **No messaging platform?** Ask user for cookies/tokens directly
- **2FA** — may appear after initial login step
- **CAPTCHA after login** (小红书, Weibo) — screenshot and send to user
