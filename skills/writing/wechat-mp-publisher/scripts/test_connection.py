#!/usr/bin/env python3
"""测试 Chrome CDP 连接和公众号登录态。"""

import sys
import requests
from playwright.sync_api import sync_playwright


def test_cdp_endpoint(port: int = 9222) -> bool:
    try:
        r = requests.get(f"http://localhost:{port}/json/version", timeout=2)
        if r.status_code == 200:
            data = r.json()
            print(f"✅ Chrome CDP 端口 {port} 可达")
            print(f"   Browser: {data.get('Browser')}")
            return True
    except Exception as e:
        print(f"❌ 无法连接 Chrome CDP({port}):{e}")
        print("   请按 references/chrome-setup.md 启动带调试端口的 Chrome")
        return False
    return False


def test_mp_login(port: int = 9222) -> bool:
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp(f"http://localhost:{port}")
        except Exception as e:
            print(f"❌ Playwright 连接失败:{e}")
            return False

        if not browser.contexts:
            print("❌ 没有可用的 browser context")
            return False

        context = browser.contexts[0]
        page = context.new_page()
        page.goto("https://mp.weixin.qq.com/", wait_until="domcontentloaded")

        # 看 URL 判断登录态
        page.wait_for_timeout(2000)
        url = page.url
        if "/cgi-bin/home" in url or "/cgi-bin/loginpage" not in url:
            # 进一步确认是否在主页
            try:
                page.wait_for_selector("text=图文消息", timeout=3000)
                print("✅ 已登录公众号后台")
                page.close()
                return True
            except Exception:
                pass

        print("⚠️  未登录或登录态过期,请在浏览器里手动扫码")
        print(f"   当前 URL: {url}")
        page.close()
        return False


def main():
    port = 9222
    if not test_cdp_endpoint(port):
        sys.exit(1)
    if not test_mp_login(port):
        sys.exit(2)
    print("\n🎉 连接和登录态都正常,可以开始用了")


if __name__ == "__main__":
    main()
