#!/usr/bin/env python3
"""把转换后的 HTML 填进公众号编辑器,默认保存为草稿。

用法:
    python fill_article.py --content content.json [--editor-url URL]
                           [--save-draft] [--screenshot path.png]

content.json 是 md_to_html.py 的输出。
"""

import sys
import json
import argparse
import time
from pathlib import Path

from _browser import connect_chrome, find_or_open_mp_tab, is_logged_in


def find_editor_page(context, editor_url: str = None):
    """优先用 URL 找,找不到就找带 #title 的 tab。"""
    if editor_url:
        for page in context.pages:
            if page.url == editor_url:
                page.bring_to_front()
                return page

    # 兜底:找任何一个 mp.weixin.qq.com 上有 #title 的 tab
    for page in context.pages:
        if "mp.weixin.qq.com" not in page.url:
            continue
        try:
            if page.locator("#title").count() > 0:
                page.bring_to_front()
                return page
        except Exception:
            continue
    return None


def fill_title(page, title: str):
    """填标题。"""
    title_input = page.locator("#title").first
    if title_input.count() == 0:
        title_input = page.locator("input[placeholder*='标题']").first
    title_input.click()
    title_input.fill(title)
    print(f"✅ 标题已填: {title}")


def fill_author(page, author: str):
    if not author:
        return
    try:
        author_input = page.locator("#author").first
        if author_input.count() == 0:
            author_input = page.locator("input[placeholder*='作者']").first
        author_input.click()
        author_input.fill(author)
        print(f"✅ 作者已填: {author}")
    except Exception as e:
        print(f"⚠️  作者填写失败(非关键): {e}")


def fill_content(page, html: str):
    """
    把 HTML 注入到富文本编辑器。
    公众号编辑器是 iframe 里的 contenteditable。
    """
    # 先尝试 iframe 方案
    try:
        # 找 iframe — 公众号编辑器 iframe 的 id 一般是 ueditor_0
        frame_locator = page.frame_locator("#ueditor_0")
        body = frame_locator.locator("body").first
        body.wait_for(state="visible", timeout=5000)

        # 用 evaluate 直接设置 innerHTML,然后派发 input 事件
        body.evaluate(
            """(el, html) => {
                el.innerHTML = html;
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            html,
        )
        print("✅ 正文已注入(iframe 方案)")
        return
    except Exception as e:
        print(f"⚠️  iframe 注入失败,尝试剪贴板方案: {e}")

    # 兜底:剪贴板粘贴
    try:
        page.context.grant_permissions(
            ["clipboard-read", "clipboard-write"],
            origin="https://mp.weixin.qq.com",
        )
        page.evaluate("html => navigator.clipboard.writeText(html)", html)
        # 点击编辑器区域 — 不同版本可能不一样
        page.locator("body").press("Tab")  # 尝试聚焦
        page.keyboard.press("Control+V")
        print("✅ 正文已粘贴(剪贴板方案)")
    except Exception as e:
        raise RuntimeError(f"两种注入方式都失败,请手动粘贴。错误: {e}")


def fill_summary(page, summary: str):
    if not summary:
        return
    try:
        # 摘要默认折叠,先点开
        try:
            page.get_by_text("摘要", exact=False).first.click(timeout=2000)
            time.sleep(0.5)
        except Exception:
            pass

        summary_input = page.locator("#js_description").first
        if summary_input.count() == 0:
            summary_input = page.locator("textarea[placeholder*='摘要']").first
        summary_input.click()
        summary_input.fill(summary)
        print(f"✅ 摘要已填: {summary[:30]}...")
    except Exception as e:
        print(f"⚠️  摘要填写失败(非关键,可手动补): {e}")


def save_draft(page):
    """点击"保存为草稿"。"""
    try:
        btn = page.get_by_text("保存为草稿").first
        btn.click(timeout=5000)
        # 等待"保存成功"提示
        time.sleep(2)
        try:
            page.get_by_text("保存成功", exact=False).wait_for(timeout=8000)
            print("✅ 已保存为草稿")
            return True
        except Exception:
            # 有的版本提示文案不一样,姑且认为成功
            print("✅ 已点击保存(未检测到成功提示,请目视确认)")
            return True
    except Exception as e:
        print(f"❌ 保存草稿失败: {e}")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", required=True, help="md_to_html.py 输出的 JSON")
    ap.add_argument("--editor-url", default=None, help="编辑器 tab 的 URL")
    ap.add_argument("--author", default="", help="作者名")
    ap.add_argument("--save-draft", action="store_true", help="填充后自动保存草稿")
    ap.add_argument("--screenshot", default=None, help="完成后截图路径")
    ap.add_argument("--port", type=int, default=9222)
    args = ap.parse_args()

    content = json.loads(Path(args.content).read_text(encoding="utf-8"))

    p, browser, context = connect_chrome(args.port)
    try:
        page = find_editor_page(context, args.editor_url)
        if page is None:
            print("❌ 找不到编辑器 tab,请先运行 open_editor.py")
            sys.exit(1)

        page.bring_to_front()
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(1000)

        fill_title(page, content["title"])
        fill_author(page, args.author)
        fill_content(page, content["html"])

        if content.get("summary"):
            fill_summary(page, content["summary"])

        if content.get("image_placeholders"):
            print(
                f"\n⚠️  正文有 {len(content['image_placeholders'])} 处图片占位符未替换:"
            )
            for i, desc in enumerate(content["image_placeholders"]):
                print(f"   [{i}] {desc}")
            print("   请用 upload_cover.py 上传图片或在浏览器里手动插入")

        if args.save_draft:
            save_draft(page)

        if args.screenshot:
            page.screenshot(path=args.screenshot, full_page=True)
            print(f"✅ 截图保存到 {args.screenshot}")

        print("\n🎉 完成。请在浏览器里目视检查最终效果。")

    finally:
        p.stop()


if __name__ == "__main__":
    main()
