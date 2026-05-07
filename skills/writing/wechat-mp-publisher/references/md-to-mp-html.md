# Markdown → 公众号 HTML 转换规则

公众号编辑器接受标准 HTML,但有些坑要绕。

## 基本规则

| Markdown | 转出来的 HTML |
|---|---|
| `# 一级标题` | 当作公众号标题(单独处理,塞到 `#title` input) |
| `## 二级标题` | `<section style="...">小标题</section>`(见下) |
| 段落 | `<p style="...">...</p>` |
| `**加粗**` | `<strong style="color:#d33">...</strong>` |
| `> 引用` | `<blockquote style="...">...</blockquote>` |
| `` `代码` `` | `<code style="background:#f4f4f4;padding:2px 4px;border-radius:3px">...</code>` |
| ```` ```代码块``` ```` | `<pre style="...">...</pre>` |
| `---` | `<p style="text-align:center">· · ·</p>` |
| `[文字](url)` | **不能直接用**,见下 |
| `![alt](path)` | 上传到公众号后用返回的 CDN URL,见下 |
| `> [插图:xxx]` | 占位符,需要先让用户提供图,上传后替换 |

## 推荐的样式模板

```html
<!-- 段落 -->
<p style="margin:0 0 14px 0;font-size:15px;line-height:1.75;color:#3f3f3f;letter-spacing:0.5px;">
  正文内容
</p>

<!-- 二级小标题 -->
<section style="margin:24px 0 14px 0;font-size:17px;font-weight:bold;color:#222;border-left:3px solid #d33;padding-left:10px;">
  小标题
</section>

<!-- 引用 -->
<blockquote style="margin:14px 0;padding:8px 14px;border-left:3px solid #ccc;color:#666;font-size:14px;background:#fafafa;">
  引用内容
</blockquote>

<!-- 代码块 -->
<pre style="background:#f4f4f4;padding:12px;border-radius:4px;font-size:13px;overflow-x:auto;font-family:Menlo,Monaco,Consolas,monospace;">
<code>代码内容</code>
</pre>

<!-- 图片 -->
<p style="text-align:center;margin:14px 0;">
  <img src="CDN_URL" style="max-width:100%;border-radius:4px;" />
</p>

<!-- 分割 -->
<p style="text-align:center;color:#999;margin:20px 0;letter-spacing:8px;">· · ·</p>
```

## 链接处理(坑点)

公众号正文里的 `<a href="...">` 在普通账号下**不能跳转外部链接**,只能跳:

- 本号历史文章(`mp.weixin.qq.com/s/...`)
- 微信内的小程序、视频号
- 备案过的"白名单"域名(企业号才有)

普通号的处理方式(选一个):

1. **去掉链接,文字保留**,在文末加"原文链接见『阅读原文』",然后在后台设置"阅读原文"指向那个 URL
2. **改成脚注**:正文写 `xxx[1]`,文末列出 `[1] https://...`(用户复制粘贴)
3. **如果是公众号文章互链**,保留 `<a>` 没问题

转换器默认走方案 1,并提醒用户:"文中有 N 个外链,我已转成『阅读原文』格式,你最想保留哪一个作为『阅读原文』?"

## 图片处理流程

Markdown 里的 `![](path/to/img.jpg)` 要这样处理:

1. 解析出所有图片本地路径
2. 调用 `scripts/upload_cover.py` 的 `upload_image()` 函数(同样的接口),传给公众号素材库
3. 拿到返回的 `mmbiz.qpic.cn` URL
4. 替换 HTML 里的 `src`

如果图片是 URL(用户从网上贴的),要先下载到本地再上传 — 公众号不接受外部图片直接引用(会被替换成空)。

## 转换脚本入口

```python
# scripts/md_to_html.py
import markdown
from bs4 import BeautifulSoup

def md_to_mp_html(md_text: str) -> dict:
    """
    返回 {
        "title": str,       # 一级标题
        "summary": str,     # 摘要(从首段或显式标记)
        "html": str,        # 正文 HTML
        "image_placeholders": list[str],  # 待替换的图片占位
        "external_links": list[dict],     # 待处理的外链
    }
    """
    ...
```

实现细节见脚本本身,这里只列规则。

## 字数统计

公众号编辑器右下角有字数,但最准的还是自己算。规则:

- 中文字符 = 1 字
- 英文单词 = 1 字
- 标点 = 不计
- HTML 标签 = 不计

字数提醒阈值:
- < 500 字:太短,问用户要不要扩写
- 500–2500 字:理想
- 2500–4000 字:可以,但提醒"用户阅读完成率会下降"
- &gt; 4000 字:建议拆成上下篇
