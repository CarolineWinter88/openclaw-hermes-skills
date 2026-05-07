#!/usr/bin/env python3
"""把 Markdown 转成公众号风格的内联样式 HTML。

用法:
    python md_to_html.py input.md --out output.json

输出 JSON:
    {
        "title": "...",
        "summary": "...",
        "html": "...",
        "image_placeholders": ["插图描述", ...],
        "external_links": [{"text": "...", "url": "..."}, ...],
        "word_count": 1234
    }
"""

import sys
import json
import re
import argparse
from pathlib import Path

import markdown
from bs4 import BeautifulSoup


# 样式表 — 修改这里就能改公众号文章的视觉风格
STYLES = {
    "p": "margin:0 0 14px 0;font-size:15px;line-height:1.75;color:#3f3f3f;letter-spacing:0.5px;",
    "h2": "margin:24px 0 14px 0;font-size:17px;font-weight:bold;color:#222;border-left:3px solid #d33;padding-left:10px;",
    "h3": "margin:20px 0 12px 0;font-size:16px;font-weight:bold;color:#333;",
    "strong": "color:#d33;font-weight:bold;",
    "blockquote": "margin:14px 0;padding:8px 14px;border-left:3px solid #ccc;color:#666;font-size:14px;background:#fafafa;",
    "code_inline": "background:#f4f4f4;padding:2px 6px;border-radius:3px;font-size:13px;color:#c7254e;font-family:Menlo,Monaco,Consolas,monospace;",
    "pre": "background:#f4f4f4;padding:12px;border-radius:4px;font-size:13px;overflow-x:auto;font-family:Menlo,Monaco,Consolas,monospace;line-height:1.6;",
    "img_wrap": "text-align:center;margin:14px 0;",
    "img": "max-width:100%;border-radius:4px;",
    "hr_replacement": '<p style="text-align:center;color:#999;margin:20px 0;letter-spacing:8px;">· · ·</p>',
    "ul": "margin:0 0 14px 0;padding-left:20px;font-size:15px;line-height:1.75;color:#3f3f3f;",
    "ol": "margin:0 0 14px 0;padding-left:20px;font-size:15px;line-height:1.75;color:#3f3f3f;",
    "li": "margin-bottom:6px;",
}


def count_words(text: str) -> int:
    """中文按字,英文按词。"""
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    english = len(re.findall(r"[a-zA-Z]+", text))
    return chinese + english


def extract_image_placeholders(md_text: str) -> tuple[str, list[str]]:
    """
    匹配 `> [插图:描述]` 格式的占位符,提取出来,在 md 里换成 IMG_PLACEHOLDER_N。
    后续上传图片后再替换回去。
    """
    placeholders = []
    pattern = re.compile(r"^>\s*\[插图[:：]\s*(.+?)\]\s*$", re.MULTILINE)

    def replace(m):
        placeholders.append(m.group(1).strip())
        return f"\n\n<!--IMG_PLACEHOLDER_{len(placeholders) - 1}-->\n\n"

    new_md = pattern.sub(replace, md_text)
    return new_md, placeholders


def md_to_mp_html(md_text: str) -> dict:
    # 提取一级标题作为公众号标题
    title_match = re.match(r"^#\s+(.+?)$", md_text, re.MULTILINE)
    if not title_match:
        raise ValueError("Markdown 必须以 `# 标题` 开头")
    title = title_match.group(1).strip()

    # 提取摘要(显式 `> 摘要:xxx` 标记,或第一段)
    summary_match = re.search(r"^>\s*摘要[:：]\s*(.+?)$", md_text, re.MULTILINE)
    if summary_match:
        summary = summary_match.group(1).strip()
        md_text = md_text.replace(summary_match.group(0), "")
    else:
        summary = ""  # 让 fill_article 提示用户补

    # 去掉一级标题(已经塞到 title 里)
    md_body = re.sub(r"^#\s+.+?$", "", md_text, count=1, flags=re.MULTILINE).strip()

    # 处理图片占位符
    md_body, image_placeholders = extract_image_placeholders(md_body)

    # Markdown → HTML
    html = markdown.markdown(
        md_body,
        extensions=["fenced_code", "tables", "nl2br"],
    )

    soup = BeautifulSoup(html, "html.parser")

    # 给所有元素加内联样式(公众号会丢掉 class)
    for p in soup.find_all("p"):
        p["style"] = STYLES["p"]
    for h in soup.find_all("h1"):
        # 正文里出现的 h1(理论上不应该有)降级成 h2
        h.name = "section"
        h["style"] = STYLES["h2"]
    for h in soup.find_all("h2"):
        h.name = "section"
        h["style"] = STYLES["h2"]
    for h in soup.find_all("h3"):
        h.name = "section"
        h["style"] = STYLES["h3"]
    for s in soup.find_all("strong"):
        s["style"] = STYLES["strong"]
    for b in soup.find_all("blockquote"):
        b["style"] = STYLES["blockquote"]
    for code in soup.find_all("code"):
        # 区分 inline code 和 pre > code
        if code.parent and code.parent.name == "pre":
            continue
        code["style"] = STYLES["code_inline"]
    for pre in soup.find_all("pre"):
        pre["style"] = STYLES["pre"]
    for ul in soup.find_all("ul"):
        ul["style"] = STYLES["ul"]
    for ol in soup.find_all("ol"):
        ol["style"] = STYLES["ol"]
    for li in soup.find_all("li"):
        li["style"] = STYLES["li"]

    # 处理图片
    for img in soup.find_all("img"):
        wrapper = soup.new_tag("p", style=STYLES["img_wrap"])
        img["style"] = STYLES["img"]
        img.replace_with(wrapper)
        wrapper.append(img)

    # 处理外链(普通号不能跳外部链接)
    external_links = []
    for a in soup.find_all("a"):
        href = a.get("href", "")
        text = a.get_text()
        if "mp.weixin.qq.com" in href:
            # 公众号互链可以保留
            continue
        external_links.append({"text": text, "url": href})
        # 移除链接,保留文字,加角标
        idx = len(external_links)
        a.replace_with(f"{text}[{idx}]")

    # 处理 hr
    for hr in soup.find_all("hr"):
        hr.replace_with(BeautifulSoup(STYLES["hr_replacement"], "html.parser"))

    # 处理图片占位符注释
    final_html = str(soup)
    for i, desc in enumerate(image_placeholders):
        placeholder_html = (
            f'<p style="{STYLES["img_wrap"]}">'
            f'<span style="display:inline-block;padding:40px;background:#f4f4f4;color:#999;font-size:13px;border:1px dashed #ccc;border-radius:4px;">'
            f'[待上传:{desc}]</span></p>'
        )
        final_html = final_html.replace(f"<!--IMG_PLACEHOLDER_{i}-->", placeholder_html)

    # 如果有外链,在文末加脚注
    if external_links:
        footnote = '<p style="margin:24px 0 0 0;font-size:13px;color:#999;border-top:1px solid #eee;padding-top:12px;">参考链接:</p>'
        for i, link in enumerate(external_links, 1):
            footnote += (
                f'<p style="margin:4px 0;font-size:12px;color:#999;word-break:break-all;">'
                f'[{i}] {link["url"]}</p>'
            )
        final_html += footnote

    return {
        "title": title,
        "summary": summary,
        "html": final_html,
        "image_placeholders": image_placeholders,
        "external_links": external_links,
        "word_count": count_words(md_body),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="Markdown 文件路径")
    ap.add_argument("--out", default=None, help="输出 JSON 路径,默认 stdout")
    args = ap.parse_args()

    md_text = Path(args.input).read_text(encoding="utf-8")
    result = md_to_mp_html(md_text)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"✅ 已写入 {args.out}")
        print(f"   标题:{result['title']}")
        print(f"   字数:{result['word_count']}")
        print(f"   待替换图片:{len(result['image_placeholders'])} 张")
        print(f"   外链脚注:{len(result['external_links'])} 个")
    else:
        print(output)


if __name__ == "__main__":
    main()
