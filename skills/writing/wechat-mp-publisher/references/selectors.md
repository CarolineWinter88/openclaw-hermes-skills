# 公众号编辑器 Selector 登记

公众号后台 DOM 经常改,这里记录**当前已知可用**的 selector。失效时按"兜底策略"找新的,然后回来更新这个文件。

最后更新:2026-05(以实际页面为准,任何不一致以页面为准)

---

## 登录页 → 主页

| 元素 | Selector | 备注 |
|---|---|---|
| 扫码二维码 | `.login__type__container__scan__qrcode` | 不要自动化,用户手动扫 |
| 登录成功后跳转 | URL 包含 `/cgi-bin/home` | 用 `page.wait_for_url("**/cgi-bin/home**")` |

## 主页 → 新建图文

| 元素 | Selector / 文本 | 备注 |
|---|---|---|
| 左侧"图文消息"入口 | `text=图文消息` 或 `a[href*="appmsg"]` | 用 text 兜底 |
| "新的创作" → "写新图文" | `text=写新图文` | 会打开新 tab,需要 `context.expect_page()` |

## 编辑器页面

| 元素 | Selector | 兜底 |
|---|---|---|
| 标题输入框 | `#title` | `input[placeholder*="标题"]` |
| 作者输入框 | `#author` | `input[placeholder*="作者"]` |
| 正文 contenteditable | `#ueditor_0` (iframe) → `body.view` | iframe 切换:`page.frame_locator("#ueditor_0").locator("body")` |
| 摘要展开按钮 | `text=摘要` 或 `.js_desc` | 摘要默认折叠,点开才看得到输入框 |
| 摘要输入框 | `#js_description` | 在弹出的面板里 |
| 封面图上传按钮 | `text=封面` 然后里面的"从本地上传" | 先点"封面"展开右侧面板 |
| 正文工具栏"图片"按钮 | `.edui-default[title='图片']` | 兜底:`get_by_role("button", name="图片")`。注意不要点到正文里的"图片"两字 |
| 上传后的"使用/确定"按钮 | `text=下一步` / `text=使用` / `text=确定` | 不同入口文案不一样,逐个尝试 |
| 原创声明开关 | `text=声明原创` | 默认关 |
| 保存为草稿 | `text=保存为草稿` | 灰色按钮,在底部 |
| 预览 | `text=预览` | 会发预览到关注的小号 |
| 群发 | `text=群发` | 红色,危险按钮 |

## 富文本注入(关键技巧)

正文区是 iframe 包着的 contenteditable。**不要用键盘逐字输入**,应该用 JS 直接设 innerHTML:

```python
frame = page.frame_locator("#ueditor_0")
body = frame.locator("body")
body.evaluate(f"el => el.innerHTML = arguments[0]", html_content)
# 触发一次 input 事件让编辑器知道内容变了
body.evaluate("el => el.dispatchEvent(new Event('input', {bubbles: true}))")
```

如果编辑器不认 innerHTML 注入(有时富文本编辑器会重写),退而求其次:

```python
# 把 HTML 复制到剪贴板,然后粘贴
page.evaluate("navigator.clipboard.writeText(arguments[0])", html_content)
body.click()
page.keyboard.press("Control+V")  # macOS 上是 Meta+V
```

剪贴板方案需要页面有剪贴板权限,在 Playwright 里需要:

```python
context.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://mp.weixin.qq.com")
```

## 兜底策略:selector 失效时

按这个顺序试:

1. **看 placeholder / aria-label**:`input[placeholder*="标题"]`,`button[aria-label*="保存"]`
2. **看可见文本**:`page.get_by_text("保存为草稿").click()`
3. **看 role**:`page.get_by_role("button", name="保存为草稿")`
4. **截图给用户**,让用户用浏览器开发者工具看一下当前的 class/id,然后回来更新这个文件

更新格式:在表格里添加新 selector,旧的注释掉但保留(`~~old-selector~~`),写明日期。
