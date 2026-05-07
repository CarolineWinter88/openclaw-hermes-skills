# Chrome 远程调试设置

公众号后台风控很严,**新无痕浏览器登录会反复触发设备验证、扫码、滑块**。最稳的做法是让 Playwright 连接用户**已经在用的 Chrome**(用户的登录态、Cookie、设备指纹都在)。

## 用户需要做的事(一次性)

### macOS

完全退出 Chrome(⌘Q,不是关窗口),然后在终端执行:

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.chrome-mp-profile"
```

第一次启动是干净的 profile,需要登录 Google 账号(可选)和扫码登录公众号。之后这个 profile 一直保留登录态,下次启动同样命令即可。

> 为什么用独立的 `--user-data-dir`?因为如果连接用户日常用的 Chrome profile,Chrome 会拒绝(已有进程占用)。独立 profile 让自动化和日常浏览不冲突。

### Windows

```powershell
"C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --remote-debugging-port=9222 `
  --user-data-dir="%USERPROFILE%\.chrome-mp-profile"
```

### Linux

```bash
google-chrome \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.chrome-mp-profile" &
```

## 验证连接

在另一个终端:

```bash
curl http://localhost:9222/json/version
```

应该返回 JSON,里面有 `webSocketDebuggerUrl`。

## Playwright 连接代码片段

```python
from playwright.sync_api import sync_playwright

def connect_to_chrome():
    p = sync_playwright().start()
    browser = p.chromium.connect_over_cdp("http://localhost:9222")
    # 用现有的上下文,不要 new_context(那会丢失 cookie)
    context = browser.contexts[0]
    return p, browser, context
```

**关键点**:用 `browser.contexts[0]`,不要 `browser.new_context()`。后者会建一个空 context,登录态就没了。

## 常见报错

| 报错 | 原因 | 解决 |
|---|---|---|
| `connect ECONNREFUSED 127.0.0.1:9222` | Chrome 没启动调试端口 | 重启 Chrome 加 `--remote-debugging-port=9222` |
| `Target closed` | Chrome 被用户关了 | 重启 Chrome |
| `Browser has been closed` | 同上 | 同上 |
| 打开 mp.weixin.qq.com 跳到登录页 | 登录态过期 | 让用户在 tab 里手动扫码 |

## 不要做的事

- ❌ 不要用 `playwright.chromium.launch()` 启动新浏览器去登录公众号
- ❌ 不要试图自动填扫码二维码或自动验证滑块
- ❌ 不要用 `--headless`,公众号会检测
- ❌ 不要用代理或 VPN(可能触发地理风控)
