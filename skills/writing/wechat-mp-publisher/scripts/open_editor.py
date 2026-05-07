#!/usr/bin/env python3
"""打开公众号后台并进入"新的创作"编辑器。"""

import sys
import argparse
from _browser import connect_chrome, find_or_open_mp_tab, is_logged_in


def open_editor(port: int = 9222):
    p, browser, context = connect_chrome(port)
    try:
        page = find_or_open_mp_tab(context)

        # 等一下页面就绪
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(1500)

        if not is_logged_in(page):
            print("⚠️  未登录,请在浏览器中手动扫码登录公众号后台")
            print("   登录后请重新运行这个脚本")
            return None

        print("✅ 已登录,正在打开编辑器...")

        # 进入图文消息列表 → 新的创作
        # 有的版本是直接 https://mp.weixin.qq.com/cgi-bin/appmsg
        # 我们走 URL 跳转最稳
        appmsg_url = (
            "https://mp.weixin.qq.com/cgi-bin/appmsg?"
            "t=media/appmsg_edit_v2&action=edit&isNew=1&type=77"
        )

        with context.expect_page(timeout=10000) as new_page_info:
            # 有的入口是新窗口,有的是同窗;先尝试同窗跳转
            page.goto(appmsg_url)
        editor = new_page_info.value if new_page_info.value else page

        # 如果上面没新开窗口,editor 就是 page 本身
        if editor.url.startswith("about:") or editor.url == page.url:
            editor = page

        editor.wait_for_load_state("domcontentloaded")
        editor.wait_for_timeout(2000)

        # 验证编辑器加载成功:有 #title input
        try:
            editor.wait_for_selector("#title, input[placeholder*='标题']", timeout=10000)
            print(f"✅ 编辑器已打开: {editor.url}")
            print(f"   把这个 URL 传给 fill_article.py 的 --editor-url 参数")
            return editor.url
        except Exception:
            print("❌ 编辑器加载失败,可能 selector 变了。请截图检查页面。")
            return None

    finally:
        # 不要 close browser,那是用户自己的 Chrome
        p.stop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9222)
    args = ap.parse_args()

    url = open_editor(args.port)
    if url is None:
        sys.exit(1)
    print(url)


if __name__ == "__main__":
    main()
