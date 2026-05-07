#!/usr/bin/env python3
"""上传封面图到公众号编辑器。

封面只有一张,流程比较固定:
  1. 点击"封面"展开右侧上传面板
  2. 点"从本地上传"
  3. 选文件 → 等上传 → 点确认

正文配图请用 upload_inline_images.py。

用法:
    python upload_cover.py --image cover.jpg [--editor-url URL]
"""

import sys
import argparse
import time
from pathlib import Path

from _browser import connect_chrome
from _image_upload import (
    find_image_file_input,
    wait_for_upload_complete,
    click_confirm_use,
)


def open_cover_panel(page) -> bool:
    """点击"封面"展开右侧面板。"""
    candidates = [
        page.get_by_text("封面", exact=False),
        page.locator(".js_cover"),
    ]
    for loc in candidates:
        try:
            loc.first.click(timeout=3000)
            time.sleep(1)
            return True
        except Exception:
            continue
    return False


def click_local_upload(page) -> bool:
    """点击"从本地上传"。某些版本可能省略这一步,直接出 file input。"""
    for text in ["从本地上传", "本地上传", "上传图片"]:
        try:
            page.get_by_text(text, exact=False).first.click(timeout=2000)
            time.sleep(1)
            return True
        except Exception:
            continue
    return False  # 即使没找到也继续 — 可能直接就是 file input


def upload_cover(page, image_path: str) -> bool:
    image = Path(image_path)
    if not image.exists():
        raise FileNotFoundError(f"图片不存在: {image_path}")

    if not open_cover_panel(page):
        raise RuntimeError(
            "找不到封面入口,可能 selector 变了,需要更新 selectors.md"
        )

    click_local_upload(page)  # 找不到也继续

    inp = find_image_file_input(page)
    if inp is None:
        raise RuntimeError("找不到文件上传 input")

    inp.set_input_files(str(image.resolve()))
    print(f"✅ 已选择文件: {image.name}")

    if not wait_for_upload_complete(page):
        print("⚠️  上传可能还在进行中,请目视确认")

    if click_confirm_use(page):
        print("✅ 已确认使用")
        return True

    print("⚠️  上传完成但未找到确认按钮,请在浏览器里手动点确定")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--editor-url", default=None)
    ap.add_argument("--port", type=int, default=9222)
    args = ap.parse_args()

    p, browser, context = connect_chrome(args.port)
    try:
        target = None
        for page in context.pages:
            if "mp.weixin.qq.com" in page.url and "appmsg" in page.url:
                if args.editor_url and page.url != args.editor_url:
                    continue
                target = page
                break

        if target is None:
            print("❌ 没找到编辑器 tab")
            sys.exit(1)

        target.bring_to_front()
        upload_cover(target, args.image)

    finally:
        p.stop()


if __name__ == "__main__":
    main()
