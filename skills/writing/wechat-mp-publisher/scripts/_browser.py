"""公用的 Chrome 连接逻辑。其他脚本 import 它。"""

from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page


def connect_chrome(port: int = 9222):
    """
    返回 (playwright, browser, context),调用方负责 stop。

    用法:
        p, browser, ctx = connect_chrome()
        try:
            page = ctx.new_page()
            ...
        finally:
            p.stop()
    """
    p = sync_playwright().start()
    try:
        browser = p.chromium.connect_over_cdp(f"http://localhost:{port}")
    except Exception as e:
        p.stop()
        raise RuntimeError(
            f"无法连接 Chrome CDP(端口 {port})。"
            f"请按 references/chrome-setup.md 启动带 --remote-debugging-port=9222 的 Chrome。"
            f"原始错误:{e}"
        )

    if not browser.contexts:
        p.stop()
        raise RuntimeError("Chrome 没有可用 context,请先在浏览器里打开任意标签页")

    context = browser.contexts[0]
    return p, browser, context


def find_or_open_mp_tab(context: BrowserContext) -> Page:
    """
    在已打开的 tab 里找公众号后台,没有就新开一个。
    避免反复创建 tab 浪费用户屏幕。
    """
    for page in context.pages:
        if "mp.weixin.qq.com" in page.url:
            page.bring_to_front()
            return page

    page = context.new_page()
    page.goto("https://mp.weixin.qq.com/", wait_until="domcontentloaded")
    return page


def is_logged_in(page: Page) -> bool:
    """简单判断登录态。"""
    if "/cgi-bin/loginpage" in page.url:
        return False
    if "/cgi-bin/home" in page.url:
        return True
    # URL 看不出来,看页面元素
    try:
        page.wait_for_selector("text=图文消息", timeout=2000)
        return True
    except Exception:
        return False
