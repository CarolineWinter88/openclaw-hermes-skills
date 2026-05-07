"""共享的图片上传辅助函数。

公众号上传图片到素材库的流程在不同入口(封面/正文/图片库)
长得不太一样,但核心三步是一致的:
  1. 找到接受图片的 <input type="file">
  2. set_input_files()
  3. 等待上传完成,获取图片在 CDN 上的 URL
"""

import time
from pathlib import Path


def find_image_file_input(page_or_frame, timeout: float = 5.0):
    """
    在给定页面/iframe 范围内找一个能接受图片的 file input。
    返回 Locator 或 None。
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        inputs = page_or_frame.locator("input[type='file']")
        count = inputs.count()
        for i in range(count):
            inp = inputs.nth(i)
            accept = inp.get_attribute("accept") or ""
            # 接受所有图片或没限制的都算
            if "image" in accept or accept == "":
                return inp
        time.sleep(0.3)
    return None


def wait_for_upload_complete(page, timeout: float = 30.0) -> bool:
    """等待"上传中"提示消失,或者"上传成功"提示出现。"""
    deadline = time.time() + timeout

    while time.time() < deadline:
        # 优先看是否有"上传成功"
        try:
            success = page.get_by_text("上传成功", exact=False).first
            if success.count() > 0 and success.is_visible():
                return True
        except Exception:
            pass

        # 看"上传中""加载中"是否还在
        try:
            loading = page.locator("text=/上传中|加载中|loading/i").first
            if loading.count() == 0 or not loading.is_visible():
                # 没有 loading 提示,说明可能已完成
                # 再等 0.5 秒确认稳定
                time.sleep(0.5)
                if loading.count() == 0 or not loading.is_visible():
                    return True
        except Exception:
            pass

        time.sleep(0.5)
    return False


def click_confirm_use(page, timeout: float = 10.0) -> bool:
    """
    上传后通常会出现一个对话框,需要点"下一步""使用""确定"之类的按钮。
    遍历常见文案,点第一个可见的。
    """
    candidates = ["下一步", "使用", "确定", "确认", "完成", "插入"]
    deadline = time.time() + timeout

    while time.time() < deadline:
        for text in candidates:
            try:
                btn = page.get_by_text(text, exact=True).first
                if btn.count() > 0 and btn.is_visible():
                    btn.click()
                    return True
            except Exception:
                continue
        time.sleep(0.5)
    return False


def extract_uploaded_image_url(page, timeout: float = 5.0) -> str | None:
    """
    上传成功后,从最近插入到编辑器的 <img> 里抓 mmbiz.qpic.cn 的 URL。
    用法:在调用 click_confirm_use 之后调用本函数。
    """
    deadline = time.time() + timeout

    while time.time() < deadline:
        try:
            # 在主页面或 iframe 里找最新的 mmbiz 图
            urls = page.evaluate(
                """() => {
                    const allImgs = [];
                    // 主文档
                    document.querySelectorAll('img').forEach(img => {
                        if (img.src && img.src.includes('mmbiz.qpic.cn')) {
                            allImgs.push(img.src);
                        }
                    });
                    // 编辑器 iframe
                    const ifr = document.querySelector('#ueditor_0');
                    if (ifr && ifr.contentDocument) {
                        ifr.contentDocument.querySelectorAll('img').forEach(img => {
                            if (img.src && img.src.includes('mmbiz.qpic.cn')) {
                                allImgs.push(img.src);
                            }
                        });
                    }
                    return allImgs;
                }"""
            )
            if urls:
                return urls[-1]  # 最新插入的
        except Exception:
            pass
        time.sleep(0.5)
    return None


def upload_single_image(page, image_path: str, *, expect_inline: bool = True) -> dict:
    """
    上传一张图片到素材库,返回 {"ok": bool, "url": str|None, "error": str|None}。

    expect_inline=True 表示这是给正文用的(会自动尝试拿 CDN URL),
    expect_inline=False 用于封面这种不需要拿 URL 的场景。

    调用前提:页面已经处于"可以选文件"的状态(对话框已打开)。
    """
    image = Path(image_path)
    if not image.exists():
        return {"ok": False, "url": None, "error": f"图片不存在: {image_path}"}

    inp = find_image_file_input(page)
    if inp is None:
        return {"ok": False, "url": None, "error": "找不到图片上传 input"}

    inp.set_input_files(str(image.resolve()))

    if not wait_for_upload_complete(page):
        return {"ok": False, "url": None, "error": "上传超时"}

    # 点"下一步/使用/确定"
    click_confirm_use(page)

    if expect_inline:
        url = extract_uploaded_image_url(page)
        return {"ok": True, "url": url, "error": None if url else "已上传但未拿到 URL"}
    return {"ok": True, "url": None, "error": None}
