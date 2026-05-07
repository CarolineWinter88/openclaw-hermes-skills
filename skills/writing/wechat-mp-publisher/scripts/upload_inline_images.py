#!/usr/bin/env python3
"""批量上传正文配图,并替换 Markdown / HTML 中的图片占位符。

两种工作模式:

模式 A(推荐,默认):预上传 + 替换 HTML
  1. 在编辑器里逐张上传图片到素材库
  2. 拿到每张图的 mmbiz.qpic.cn URL
  3. 把 content.json 里 HTML 的占位符 ([待上传:xxx]) 替换成真实 <img>
  4. 重新填一次正文(用 fill_article 的逻辑)

  好处:用户在编辑器里看到的是已经排好版的成品,不会有图突然冒出来。
  缺点:要重填正文一次。

模式 B:逐张点击"图片"按钮原地插入
  1. 把光标移到正文末尾
  2. 逐张点编辑器工具栏的"图片"按钮上传插入
  3. 不修改 HTML,直接在编辑器里就完成

  好处:不用重填正文。
  缺点:图片只会按上传顺序追加到末尾,占位符位置丢失。

用法(模式 A):
    python upload_inline_images.py --content content.json \\
           --images img1.jpg img2.jpg img3.jpg \\
           [--editor-url URL]

    图片顺序对应 content.json 里 image_placeholders 的顺序。
    数量不一致会报错(除非加 --partial 表示部分上传)。

用法(模式 B):
    python upload_inline_images.py --mode b --images img1.jpg img2.jpg
"""

import sys
import json
import argparse
import time
from pathlib import Path

from _browser import connect_chrome
from _image_upload import (
    find_image_file_input,
    wait_for_upload_complete,
    click_confirm_use,
    extract_uploaded_image_url,
)


# ---------- 通用 ----------

def find_editor_page(context, editor_url: str = None):
    if editor_url:
        for page in context.pages:
            if page.url == editor_url:
                return page
    for page in context.pages:
        if "mp.weixin.qq.com" in page.url and "appmsg" in page.url:
            return page
    return None


def open_image_dialog_in_editor(page) -> bool:
    """
    点编辑器工具栏的"图片"按钮,打开图片上传对话框。
    工具栏在 iframe 外的主文档里。
    """
    candidates = [
        ("text", "图片"),
        ("aria", "图片"),
        ("title", "图片"),
    ]
    # 先尝试明确文本"图片"按钮(避免点到正文里的"图片"两字)
    try:
        # 工具栏按钮一般在 .edui-* 或 .toolbar 类下
        btn = page.locator(
            ".edui-default[title='图片'], "
            ".edui-default:has-text('图片'), "
            "div[title='图片']"
        ).first
        if btn.count() > 0:
            btn.click(timeout=3000)
            time.sleep(1)
            return True
    except Exception:
        pass

    # 兜底:get_by_role
    try:
        page.get_by_role("button", name="图片").first.click(timeout=3000)
        time.sleep(1)
        return True
    except Exception:
        pass

    return False


# ---------- 模式 A:上传到素材库,拿 URL,替换 HTML ----------

def upload_for_url(page, image_path: str) -> str | None:
    """
    打开图片对话框 → 上传 → 拿到 CDN URL → 关掉对话框/撤销插入。
    返回 URL 或 None。

    注意:为了"只拿 URL 不真的把图插进正文",上传后需要把刚刚插入的
    图删掉(Ctrl+Z 或者删掉最后一张 img)。
    """
    if not open_image_dialog_in_editor(page):
        return None

    inp = find_image_file_input(page)
    if inp is None:
        return None

    inp.set_input_files(str(Path(image_path).resolve()))
    if not wait_for_upload_complete(page):
        return None

    click_confirm_use(page)
    time.sleep(1)

    url = extract_uploaded_image_url(page)

    # 撤销刚刚的插入(图已经在素材库了,撤销不影响 URL 有效性)
    if url:
        try:
            # 在 iframe 里发 Ctrl+Z
            page.keyboard.press("Control+Z")
            time.sleep(0.3)
        except Exception:
            pass

    return url


def replace_placeholders_in_html(html: str, urls: list[str], placeholders: list[str]) -> str:
    """
    把 content.json 里的占位符 (style 是带虚线边框的 [待上传:xxx]) 替换成真实 img。
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")

    # 占位符的特征:span 里包含 "[待上传:" 文本
    spans = soup.find_all("span")
    placeholder_spans = []
    for span in spans:
        text = span.get_text(strip=True)
        if text.startswith("[待上传:") or text.startswith("[待上传:"):
            placeholder_spans.append(span)

    n = min(len(placeholder_spans), len(urls))
    for i in range(n):
        span = placeholder_spans[i]
        url = urls[i]
        if not url:
            continue
        # 找到 span 的父 p,整个换掉
        parent_p = span.find_parent("p")
        target = parent_p if parent_p else span
        new_html = (
            f'<p style="text-align:center;margin:14px 0;">'
            f'<img src="{url}" style="max-width:100%;border-radius:4px;" />'
            f'</p>'
        )
        new_node = BeautifulSoup(new_html, "html.parser")
        target.replace_with(new_node)

    return str(soup)


def mode_a(page, content_path: Path, image_paths: list[Path], partial: bool):
    content = json.loads(content_path.read_text(encoding="utf-8"))
    placeholders = content.get("image_placeholders", [])

    if not placeholders:
        print("⚠️  content.json 里没有图片占位符,不需要做任何事")
        return

    if len(image_paths) != len(placeholders) and not partial:
        print(f"❌ 图片数量({len(image_paths)})和占位符数量({len(placeholders)})不一致")
        print(f"   占位符:")
        for i, desc in enumerate(placeholders):
            print(f"     [{i}] {desc}")
        print(f"   要部分上传请加 --partial")
        sys.exit(1)

    urls = []
    for i, img_path in enumerate(image_paths):
        desc = placeholders[i] if i < len(placeholders) else "(超出占位符)"
        print(f"[{i+1}/{len(image_paths)}] 上传 {img_path.name}(占位符:{desc})...")
        url = upload_for_url(page, str(img_path))
        if url:
            print(f"    ✅ {url}")
            urls.append(url)
        else:
            print(f"    ❌ 上传失败")
            urls.append(None)

    # 把 URL 写回 content.json,以便后续 fill_article 使用最新版
    new_html = replace_placeholders_in_html(content["html"], urls, placeholders)
    content["html"] = new_html
    content["image_urls"] = urls  # 留个记录
    content_path.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")

    successful = sum(1 for u in urls if u)
    print(f"\n🎉 完成 {successful}/{len(image_paths)} 张")
    print(f"   content.json 已更新,占位符已替换为真实图片")
    print(f"   ⚠️  正文里还是占位符版本,需要重新跑 fill_article.py 把更新后的 HTML 填进去:")
    print(f"      python scripts/fill_article.py --content {content_path} --save-draft")


# ---------- 模式 B:直接原地插入 ----------

def mode_b(page, image_paths: list[Path]):
    """逐张点工具栏图片按钮上传,图会按顺序追加到光标位置(默认末尾)。"""
    # 先把光标移到正文末尾
    try:
        frame = page.frame_locator("#ueditor_0")
        body = frame.locator("body").first
        body.click()
        page.keyboard.press("Control+End")
    except Exception:
        pass

    for i, img_path in enumerate(image_paths):
        print(f"[{i+1}/{len(image_paths)}] 插入 {img_path.name}...")
        if not open_image_dialog_in_editor(page):
            print(f"    ❌ 找不到图片按钮")
            continue

        inp = find_image_file_input(page)
        if inp is None:
            print(f"    ❌ 找不到 file input")
            continue

        inp.set_input_files(str(img_path.resolve()))
        if not wait_for_upload_complete(page):
            print(f"    ⚠️  上传超时,继续下一张")
            continue

        click_confirm_use(page)
        time.sleep(1)
        print(f"    ✅ 已插入")

    print(f"\n🎉 完成。图片已按顺序追加到正文,你可能需要在浏览器里手动调整位置。")


# ---------- 主入口 ----------

def main():
    ap = argparse.ArgumentParser(
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=__doc__,
    )
    ap.add_argument("--content", type=Path, help="模式 A 必需:md_to_html 的输出 JSON")
    ap.add_argument("--images", nargs="+", required=True, help="图片文件路径列表")
    ap.add_argument("--editor-url", default=None)
    ap.add_argument("--mode", choices=["a", "b"], default="a", help="工作模式,见 --help")
    ap.add_argument("--partial", action="store_true", help="允许图片数和占位符数不一致")
    ap.add_argument("--port", type=int, default=9222)
    args = ap.parse_args()

    image_paths = [Path(p) for p in args.images]
    for p in image_paths:
        if not p.exists():
            print(f"❌ 图片不存在: {p}")
            sys.exit(1)

    if args.mode == "a" and not args.content:
        print("❌ 模式 A 需要 --content 参数")
        sys.exit(1)

    p, browser, context = connect_chrome(args.port)
    try:
        page = find_editor_page(context, args.editor_url)
        if page is None:
            print("❌ 没找到编辑器 tab,请先运行 open_editor.py")
            sys.exit(1)
        page.bring_to_front()
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(1000)

        if args.mode == "a":
            mode_a(page, args.content, image_paths, args.partial)
        else:
            mode_b(page, image_paths)

    finally:
        p.stop()


if __name__ == "__main__":
    main()
