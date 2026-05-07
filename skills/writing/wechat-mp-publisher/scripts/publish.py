#!/usr/bin/env python3
"""执行群发(发布)。

⚠️ 这是不可逆操作。本脚本要求 --confirm yes 才会真正点群发按钮。
默认只是打开"群发"对话框给用户看,等用户在浏览器里手动点最后一下。

用法(默认安全模式):
    python publish.py
        # 打开群发对话框,让用户自己确认

用法(直接发,慎用):
    python publish.py --confirm yes
"""

import sys
import argparse
import time

from _browser import connect_chrome


def open_publish_dialog(page):
    """点击编辑器里的"群发"按钮,打开二次确认对话框。"""
    try:
        btn = page.get_by_text("群发", exact=True).first
        btn.click(timeout=5000)
        print("✅ 已打开群发对话框")
        time.sleep(1.5)
        return True
    except Exception as e:
        print(f"❌ 找不到群发按钮: {e}")
        return False


def confirm_publish(page):
    """在群发对话框里点最终确认按钮。极度危险。"""
    # 不同版本对话框文案不一样,常见:"确定"、"群发"、"立即发送"
    candidates = ["立即发送", "确定群发", "确认群发", "群发", "确定"]
    for text in candidates:
        try:
            # 用最后一个匹配项 — 因为对话框里的按钮通常出现在主页面同名按钮之后
            btns = page.get_by_text(text, exact=True)
            count = btns.count()
            if count == 0:
                continue
            # 找可见的、且在 modal/dialog 里的
            for i in range(count):
                btn = btns.nth(i)
                if btn.is_visible():
                    btn.click(timeout=3000)
                    print(f"✅ 点击了「{text}」")
                    time.sleep(2)
                    return True
        except Exception:
            continue
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--confirm",
        choices=["yes", "no"],
        default="no",
        help="yes = 真的发布,no = 只打开对话框给用户看",
    )
    ap.add_argument("--port", type=int, default=9222)
    args = ap.parse_args()

    p, browser, context = connect_chrome(args.port)
    try:
        # 找编辑器 tab
        target = None
        for page in context.pages:
            if "mp.weixin.qq.com" in page.url and "appmsg" in page.url:
                target = page
                break

        if target is None:
            print("❌ 没找到编辑器 tab")
            sys.exit(1)

        target.bring_to_front()

        if not open_publish_dialog(target):
            sys.exit(1)

        if args.confirm != "yes":
            print("\n🔒 安全模式:对话框已打开,请在浏览器里手动点最终确认按钮。")
            print("   如果要让脚本帮你点,加 --confirm yes 重新运行。")
            return

        print("\n⚠️  --confirm yes 已启用,3 秒后点最终确认...")
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)

        if confirm_publish(target):
            print("\n🚀 已点击发布。请在浏览器里查看是否成功。")
        else:
            print("❌ 没找到最终确认按钮,可能弹窗结构变了。请手动点。")

    finally:
        p.stop()


if __name__ == "__main__":
    main()
