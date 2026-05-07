---
name: wechat-mp-publisher
description: 通过 Chrome DevTools MCP 把素材改写成公众号风格，自动登录公众号后台完成排版和发布。覆盖选题→风格化改写→Chrome自动化排版→保存草稿/发布四个环节。
tags: [wechat, 公众号, article-writing, content-publishing, weixin, social-media, 微信]
---

# 公众号风格化与自动发布

这个 skill 做四件事，可以**单独用**也可以**串起来用**：

0. **选题**（可选）— 用户没具体话题时，挖出值得写的选题
1. **风格化改写** — 把任意素材/草稿改成公众号风格（标题、钩子、节奏、口语化）
2. **Chrome 自动化排版** — 通过 Chrome DevTools MCP 连接已登录的 Chrome，把内容填进公众号后台编辑器并完成排版
3. **保存草稿 / 群发预览 / 发布** — 自动操作后台按钮

## 何时只做一部分

- 用户说「帮我写公众号」但没给话题 → 从 Step 0 选题开始
- 用户给的是一段**素材/草稿/资料**，没说要发 → 做 Step 1，把改写后的 Markdown 给他，问要不要继续上传
- 用户给的是一段**已经写好的公众号文风**的内容 → 跳过 0、1，直接做 Step 2、3
- 用户说「发布」/「上传到后台」/「推送」 → 默认做完整流程，但发布前必须二次确认

**重要原则：发布是不可逆的。** 在执行真正的「群发」动作前，必须停下来给用户看一遍最终内容（标题 + 摘要 + 字数 + 封面状态），让用户明确说「发」才能继续。默认只到「保存草稿」为止。

---

## 素材来源处理（重要）

本 skill 的 Step 1（风格化改写）需要素材。素材来源有几种，处理方式不同：

### 来源A：用户直接在对话中提供内容
直接改写即可。

### 来源B：用户说「发到邮箱的文章」或「之前发到邮箱的」
指小雨之前用 SMTP 发送到用户 QQ 邮箱（your-email@example.com）的邮件附件。
- ⚠️ `/tmp` 下的临时文件可能已被清理，不要直接 `read_file` 碰运气
- 用 `session_search` 在会话历史中检索关键词（如「hermes公众号版」「hermes小红书版」「邮件」「发送」）
- 从返回的会话摘要中定位内容，或从历史会话的附件记录中恢复
- 如果邮箱 IMAP gateway 已禁用（`# EMAIL_*` 被注释），无法直接从邮箱读取——依赖会话检索
- 详细方法见 `references/email-article-recovery.md`
- 注意区分版本：可能有多版（公众号版/小红书版/V2），让用户确认
- 恢复内容后正常进入 Step 1 改写流程

### 来源C：以前写过的文章（已发公众号）
- **不要编辑已发表文章**（会报参数错误）
- 如果需要修改已发内容，建新草稿重新发布
- 旧版留在后台作为历史版本

### 来源D：用户提供的本地文件路径
用 `read_file` 读取内容后进入 Step 1。

我们的自动化依赖**Chrome DevTools MCP（已配置 auto-connect）**，已有 Chrome 正在运行并开启远程调试。所有浏览器操作通过 `mcp_chrome_devtools_*` 工具完成，**不使用 Playwright 脚本**（目录下的 .py 脚本作为参考保留）。

如果需要重新连接 Chrome，执行：
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.chrome-mp-profile"
```

---

## Step 0: 选题（用户没明确话题时）

如果用户说「帮我写公众号」但没给具体选题，**不要瞎写**。读 `references/topic-selection.md` 走选题流程：

1. 问用户 3 个问题（定位/风格/最近想表达的事）
2. 如果用户给了领域但没具体话题，用 web_search 看最近 3 天热点，按 5 维度（相关性/价值/传播性/时效/差异化）评分，提 3 个候选
3. 用户选定 → 进入 Step 1

如果用户说「你帮我定」，就选评分最高的，简单说一句「我选了 X，因为 Y」，然后继续写，不要在选题上反复来回。

---

## Step 1: 风格化改写

读 `references/style-guide.md` 获取完整的风格规则（标题公式、开头钩子、节奏、口语化技巧、排版规范）。在写之前先读它，不要凭印象改。

### 三种风格指定方式

**A. 通用爆款风格（默认）** — 用户没指定，就按 `style-guide.md` 的通用公式来。

**B. 模仿特定大V**（如「模仿和菜头」「像半佛仙人那样」）
- 先 web_search 该作者最近 3 篇文章标题
- 提取语言习惯（人称、句子长度、比喻、口头禅、段落节奏）
- 在改写时把这些**内化进 style-guide 的框架**
- ⚠️ 学的是「招式」，不是抄段落和金句

**C. 用户提供示例文章**
- 仔细读示例，归纳出标题模式、开头钩子类型、段落长度、句式偏好、口语化程度、结尾方式
- 把归纳的规则**给用户确认**
- 确认后再改写

**D. 用户偏好风格（用户已指定风格偏好）**
- 用户偏好「墨圆大模型」风格（问句式标题 + 大家好开场 + emoji对话 + h2/h5层级 + 纯段落 + 签名结尾）
- 读 `references/style-moyuan-big-model.md` 获取完整规则
- 也适用于"技术故障排查类文章"——必须有故事线（事发→排查→反转→修复→教训）

### 输出格式

Markdown，带这些块：
- 一级标题（公众号标题，≤ 30 字）
- 一行摘要（用 `> 摘要:xxx` 标记，≤ 54 字）
- 正文（用 `##` 做小标题，段落短，口语化）
- `> [插图:描述]` 占位符标注配图位置

把改写结果保存到 `/tmp/wechat-draft-<时间戳>.md`，然后：
1. **先把全文展示给用户看**
2. 问：「改好了，要继续上传到公众号后台吗？」

⚠️ **图片占位符陷阱（重要）：** 改写时用的 `> [插图:描述]` 格式会被 `md_to_html.py` 转换成 `[待上传:xxx]` 的占位文字 HTML（`<span style="...">[待上传:xxx]</span>`）。
- **如果发布前没有用真实图片替换这些占位符，它们会作为文字内容出现在正式文章中**，读者会看到「[待上传:大盘复盘仪表盘截图]」这样的文字
- 建议策略：
  - 如果用户不需要配图 → **改写时不要加插图占位符**，纯文字段落即可
  - 如果用户需要配图 → Step 4（配图）必须实际替换所有占位符
  - 如果时间不够/无法找图 → 把占位符文字改为有意义的说明（如「此处应有配图」），而不是留一堆 `[待上传:xxx]`

### 三遍审校（改写后必须跑）

**第一遍 - 内容审校：**
- 事实准确性
- 逻辑连贯性
- 结构完整性

**第二遍 - 风格审校（降AI味核心）：**

| 高危句式 | 检测 | 替换策略 |
|----------|------|---------|
| 「不是…而是…」 | ≥1次则改 | 直接陈述 |
| 「既…又…」 | ≥1次则改 | 拆两句 |
| 「通过…实现…」 | ≥1次则改 | 删「通过」 |
| 「一方面…另一方面…」 | ≥1次则改 | 拆两段 |
| 「不仅…还…」 | ≥1次则改 | 拆开说 |
| 「无论…都…」 | **≥1次则改** | 承认局限 |
| 「从…到…」 | ≥1次则改 | 用具体过程 |
| 「让…更…」/「使…更…」 | ≥1次则改 | 说具体结果 |

**高频必改书面词汇**（每1000字≤5个）：进行、实施、开展、打造、构建、营造、赋能、助力、驱动、显著、大幅度、极大地、充分、有效、持续、综上所述、总而言之、抓手、闭环、赋能、颗粒度、触点、载体、举措、落地、场景、痛点、维度

**套话检测**（每1000字≤3个）：
- 「在当今时代」「随着科技的发展」「在XX飞速发展的今天」→ 删或用具体时间
- 「综上所述」「总而言之」「通过以上分析」→ 删或用明确立场
- 「显著提升」「大幅度提高」「极大地改善」→ 用具体数字或场景

**第三遍 - 细节审校：**
- 标点符号（全角/半角混用）
- 空行、对齐
- 错别字
- 数字格式一致性

### 敏感词检查（4大类）

1. **政治敏感** — 领导人、敏感事件、地区问题
2. **广告法禁用词** — 「最」「第一」「唯一」「顶级」「极致」
3. **虚假信息** — 未经验证的数据、夸大效果
4. **违规营销** — 医疗、金融虚假宣传

### 字数提醒

- < 500 字：太短，问用户要不要扩写
- 500–2500 字：理想
- 2500–4000 字：可接受，提醒「阅读完成率会下降」
- > 4000 字：建议拆成上下篇

---

## Step 2: 连接 Chrome 并打开公众号编辑器

公众号后台有强风控，**不要用全新无头浏览器登录**。用 Chrome DevTools MCP 连接本地已登录的 Chrome。

### 操作步骤

1. **确保 Chrome 已连接**：先调用 `mcp_chrome_devtools_list_pages()` 确认连接正常
2. **导航到公众号后台**：
   ```
   mcp_chrome_devtools_navigate_page(
     url="https://mp.weixin.qq.com/"
   )
   ```
3. **检查登录态**：用 `mcp_chrome_devtools_take_snapshot()` 看页面内容。如果出现二维码/登录界面，截图发送给用户手动扫码（用 MEDIA 写在文本中发送）
4. **登录后打开新建图文**：
   - 用 `mcp_chrome_devtools_new_page(url="https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77")` 直接打开编辑器
   - 或在主页点击「图文消息」→ 找「新的创作」/「写新图文」按钮
5. **验证编辑器加载完成**：用 `mcp_chrome_devtools_take_snapshot()` 确认有标题输入框存在

### Selector 失效处理

如果元素找不到，读 `references/selectors.md` 查兜底策略。按顺序尝试：
1. 看 placeholder / aria-label
2. 看可见文本内容
3. 用 `mcp_chrome_devtools_vision(annotate=True)` 截图定位元素

---

## Step 3: 填充内容到编辑器

### 3a. Markdown → 公众号 HTML

先用 `scripts/md_to_html.py` 把 Markdown 转成 HTML（含内联样式）：

```bash
# 首次使用需要装依赖
pip3 install markdown beautifulsoup4

# 转换
python3 scripts/md_to_html.py /tmp/draft.md --out /tmp/content.json
```

输出 JSON 结构：`{ title, summary, html, image_placeholders, external_links, word_count }`

转换规则见 `references/md-to-mp-html.md`。关键点：
- 公众号不支持外链 `<a>`，正文链接转成「阅读原文」或脚注
- `##` 小标题转成带左竖线装饰的 `<section>` 块
- 代码块用 `<pre>` + 浅灰底
- 图片先上传到公众号素材库才能用（见 Step 4）

### 3b. 填标题

用 `mcp_chrome_devtools_fill` 填入标题：

```
mcp_chrome_devtools_fill(uid="标题输入框的uid", value="文章标题")
```

先用 `mcp_chrome_devtools_take_snapshot()` 找到标题输入框的 uid。

**注意**：标题字段在保存草稿后会变为 readonly，无法再修改。标题必须一次性填对。

### 3c. 填正文（关键）

公众号编辑器使用 ProseMirror 富文本引擎。用 `mcp_chrome_devtools_evaluate_script` 注入 HTML：

```javascript
() => {
  const html = `...内联样式的完整HTML...`;
  const editor = document.querySelector('.ProseMirror') || document.querySelector('[contenteditable="true"]');
  if (!editor) throw new Error('找不到编辑器');
  editor.innerHTML = html;
  editor.dispatchEvent(new Event('input', { bubbles: true }));
  return 'OK';
}
```

⚠️ **重要已知问题：分块注入**
- 通过 MCP `evaluate_script` 注入的文章 HTML 如果 JS 函数字符串超过 ~8KB 可能静默截断
- **解决方案**：按 section（每节 ≈ 2-4KB 原始 HTML）拆成多个 evaluate_script 调用
  - 第一次用 `editor.innerHTML = html` 覆盖式注入开头几段
  - 后续用 `editor.innerHTML += html` 追加剩余部分
  - 拆分点在自然断点：标题/配图占位符/小节之间
  - 实测 3-4KB/段注入稳定
  - **每段 HTML 必须是完整闭合的独立片段**（不以 `|` 或乱码结束），否则追加后格式混乱
  - 如果使用了 `md_to_html.py`，注意 JSON 中 `html` 字段可能包含转义字符，直接在 evaluate_script 的模板字符串中嵌入
- 注入后立即用 `mcp_chrome_devtools_take_screenshot()` 截图确认效果
- 注入后稍等 2-3 秒让编辑器处理，然后触发保存
- 字数验证：注入前后对比 snapshot 中的「正文字数」确认完整

### 3d. 填作者

如果需要在编辑器设置作者，用 evaluate_script：
```javascript
() => {
  const inp = document.querySelector('#author, input[placeholder*="作者"]');
  if (inp) { inp.value = '及时雨'; inp.dispatchEvent(new Event('input', { bubbles: true })); }
  return 'OK';
}
```

### 3e. 填摘要

摘要默认折叠，先点开「摘要」区域，然后填：
```javascript
() => {
  const inp = document.querySelector('#js_description, textarea[placeholder*="摘要"]');
  if (inp) { inp.value = '摘要内容'; inp.dispatchEvent(new Event('input', { bubbles: true })); }
  return 'OK';
}
```

---

## Step 4: 封面图与正文配图

公众号要求**每篇推文必须有封面图**（推荐 900×383 或 1:1 的 900×900）。

### 处理顺序

1. **先确认所有图都有了再开始**
2. 用户没提供图就**主动问**（不要擅自用 AI 生成图，有版权风险）
3. 配图优先从 Pexels 下载真实摄影

### 4a. 封面上传

两种方式，推荐方式B：

**方式A（本地上传新图）：**
1. 在编辑器页面上点击封面区域（显示「拖拽或选择封面」）
2. 在弹出的选项中选「从图片库选择」
3. 在图片库对话框里点「上传文件」，找到本地图片
4. 选图后点「下一步」→ 裁剪（可选 2.35:1 或 1:1）→ 点「确认」
5. 上传成功后封面区域显示缩略图

**方式B（使用已有图片 — 更简单，推荐）：**
1. 点击封面区域 → 选「从图片库选择」
2. 在已有图片列表中选择一张合适的图（之前上传过的 cover-*.jpg 等）
3. 点击「下一步」→ 裁剪确认 →「确认」
4. 无需上传新文件，秒配封面

### 4b. 正文配图上传（正确流程）

公众号编辑器不支持直接引用外网图片 URL（会被替换为空）。图片必须先上传到素材库再用 CDN URL 引用。

**⛔ 不要用 CDN 注入法：** 直接往 ProseMirror innerHTML 里写 `<img src="mmbiz.qpic.cn/...">` 即使属性完整（含 `data-imgfileid`），微信的前端验证也不认——会报「必须插入一张图片」。

**✅ 正确流程：工具栏上传 → 对话框确认**

1. 在编辑器页面点击工具栏「图片」按钮打开上传对话框
2. 选「本地上传」tab
3. 点击「选择文件」按钮，用 `mcp_chrome_devtools_upload_file(uid_of_file_button, filePath)` 上传
4. 等待上传完成（对话框中显示缩略图）
5. 如需确认插入，点对话框的「确定」/「插入」按钮（不同编辑器版本按钮文案不同）
6. **验证**：用 evaluate_script 确认 `editor.querySelectorAll('img[src*="mmbiz.qpic.cn"]').length > 0` 且字数 > 0
7. 如果验证失败（字数=0）：删除注入内容 → 先写入一段文字 → 从「图片库选择」重新插入已上传的图片

**备选方案：从图片库选择（更适合已有图片）**
1. 点击「图片」→ 选「从图片库选择」tab
2. 在已上传图片列表中点击目标图片（缩略图出现选中态）
3. 点击「确定」插入到正文
4. 验证字数+图片存在

### 配图规范

- **图片主题必须区分**，不可雷同
- 文章分几个逻辑段落，每段最多配 1 张图
- 图放在该段段落结尾（视觉停顿）
- 间隔至少 2-3 个段落再插下一张图
- 封面 + 正文共 3-5 张图

---

## Step 5: 保存草稿（默认到这里就停）

填充完点击「保存」按钮。先用 `mcp_chrome_devtools_click(uid=...)` 尝试点击，如果不响应则用 evaluate_script：

```javascript
() => {
  const btns = document.querySelectorAll('button, a, span');
  for (const b of btns) {
    if (b.textContent.includes('保存') && b.offsetParent !== null) {
      b.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
      return 'clicked';
    }
  }
  return 'not found';
}
```

然后：
1. 截一张编辑器最终效果的图给用户（`mcp_chrome_devtools_take_screenshot`）
2. 输出总结：标题、字数、是否有封面、草稿位置
3. 问：「草稿已保存，你要现在去后台预览/发布，还是我直接帮你发？」

**默认到此为止。** 不要主动点「群发」。

---

## Step 6: 发布（只在用户明确确认后）

用户明确说「发」/「发布」/「推送」/「群发」之后，再执行：

### 发布流程

1. **再次展示最终内容摘要**给用户，要求一句「确认发布」才执行
2. 点击编辑器上方的「发表」按钮（`class="mass_send"`，注意不是「保存为草稿」或「预览」）
   - ⚠️ **不要用 `mcp_chrome_devtools_click`** 点这个按钮——它是 JS 事件监听绑定，CDP click 静默失败
   - ✅ **用 evaluate_script 派发事件：**
   ```javascript
   () => {
     const btns = document.querySelectorAll('button');
     for (const btn of btns) {
       if (btn.textContent.trim() === '发表' && btn.offsetParent !== null) {
         btn.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
         return 'clicked';
       }
     }
     return 'not found';
   }
   ```
3. **对话框一 — 发表设置**（弹出「发表」对话框）：
   - 群发通知：默认勾选，显示今日剩余通知次数
   - 分组通知：可选
   - 定时发表：可选
   - 点击对话框中的「发表」按钮
4. **对话框二 — 继续发表确认**（弹出二次确认对话框）：
   - 显示「已开启群发通知」
   - 点击「继续发表」按钮
5. **对话框三 — 微信验证二维码**：
   - 用 `mcp_chrome_devtools_take_screenshot()` 截二维码
   - **把 `MEDIA:/path/to/qr.png` 写在回复文本中发送给用户**
   - **不要用 send_message 工具**发送二维码（返回空/超时）
   - 二维码有效期仅 2-3 分钟，截图后立即发送并提醒用户尽快扫码
6. 用户扫码后文章才会真正发表
7. 发表后在首页「近期发表」验证状态

### ⛔ 不要从草稿列表页 inline 发表

草稿列表每张卡片悬停时出现的「发表」按钮（`uid=xx_2 link "发表" url="javascript:;"`）不可用——`mcp_chrome_devtools_click` 无法触发其 JS 事件绑定。

**正确路径：** 点「编辑」进入编辑器 → 从编辑器中点「发表」。

### 原创声明注意事项（重要）

- 发表前必须在编辑器底部「原创」区设置声明
- **作者字段会被自动填入文章标题** — 打开原创声明对话框后，「作者」输入框会预填文章标题（可能远超 8 字限制）。必须手动清除后填入正确的作者名（如「及时雨」）

**设置作者的正确方法（已验证）：**
- ❌ `mcp_chrome_devtools_fill(uid=..., value='及时雨')` — 不生效，微信框架不认 programmatic fill
- ❌ `inp.value = '及时雨'; inp.dispatchEvent(...)` — 不生效，同框架限制
- ✅ `mcp_chrome_devtools_type_text(text='及时雨')` **先 focus 输入框，再用 type_text 逐字键入**。这是唯一生效的方式。
  步骤：
  1. 用 evaluate_script 找到作者输入框并 focus：`() => { const inp = document.querySelector('input[placeholder="请输入作者"]'); if(inp) inp.focus(); return 'OK'; }`
  2. 调用 `mcp_chrome_devtools_type_text(text='及时雨')`
  3. 然后点击对话框的「确定」按钮

- **不要用** `querySelectorAll('input[placeholder="请输入作者"]')` — 这个选择器匹配所有输入框，包括标题框。要用 `.weui_dialog input[placeholder="请输入作者"]` 精确限定范围
- 如果原创声明对话框卡死（点确定无反应），强制关闭：
  ```javascript
  () => {
    document.querySelector('.weui-desktop-dialog__close')?.click();
    // 或强制隐藏
    // document.querySelector('.weui-desktop-dialog').style.display = 'none';
    // document.querySelector('.weui-desktop-mask')?.style.display = 'none';
    return 'closed';
  }
  ```
- 已知 bug：字符计数器显示 0/8（即使已填入文字），不影响提交
- 已发表的文章**不可补设原创声明**。补救方案：用微信「订阅号助手」App 修改，或删除文章重建草稿重新发表

### 发布卡点排查

- 点「发表」后什么都没发生？→ 检查封面图是否已设置（无封面时发表按钮会关闭对话框但不发表）
- 点「发表」弹出参数错误？→ 不要编辑已发表文章的 appmsgid，建新草稿更稳定
- 对话框卡死后会话超时恢复：导航到 mp.weixin.qq.com 获取登录二维码，截图 MEDIA 发送用户扫码，扫码后从首页链接触发新会话

### 已知陷阱

**陷阱 1：CDN 注入图片不通过验证（关键）**

即使你把 `<img src="https://mmbiz.qpic.cn/..." class="rich_pages wxw-img js_insertlocalimg" data-imgfileid="100000XXX">` 完美注入 ProseMirror 的 innerHTML，微信前端的 validation 仍然可能报「必须插入一张图片」。原因是微信的校验依赖内部状态而非 DOM 检查——直接操作 innerHTML 绕过了微信的内部状态机。

**正确做法**：不要用 evaluate_script 注入图片。必须走 UEeditor/ProseMirror 工具栏的「图片」按钮上传流程，让微信自身的状态机记录图片插入事件。

**正确插入图片的完整手动/半自动流程：**
1. 在编辑器页面点击工具栏「图片」→ 弹出上传对话框
2. 选「本地上传」→ 点「选择文件」→ 用 `mcp_chrome_devtools_upload_file(uid, filePath)` 上传图片
3. 上传后对话框显示缩略图 +「确定」按钮 → 点「确定」插入
4. **验证**：用 evaluate_script 检查 `editor.querySelectorAll('img[src*="mmbiz.qpic.cn"]').length > 0 && hasText`——正文有图且有文字

如果已经上传到图片库但未插入，可以走「从图片库选择」：关闭当前对话框 → 重新点「图片」→ 选「从图片库选择」 → 点击已上传的图片 → 「确定」。

**陷阱 2：JS 驱动的按钮需要 MouseEvent 分发**

微信后台大量使用 `javascript:;` 链接和 CDP-hidden 事件监听。`mcp_chrome_devtools_click(uid=...)` 在这些元素上常静默失败（返回 success 但无效果）。

**解决方案**：用 evaluate_script 派发原生事件：
```javascript
() => {
  const btn = document.querySelector('button.mass_send, a:has(span.send_wording)');
  if (!btn) return 'not found';
  btn.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
  return 'dispatched';
}
```
这个方式对 `class="mass_send"` 的发表按钮尤其有效。

**陷阱 3：inline「发表」按钮在草稿列表页不工作**

草稿列表每张卡片悬停时出现的 inline 「发表」按钮(`uid=.._2 link "发表" url="javascript:;`)——点击无效。原因是该按钮是一个浮层内元素，CDP 的 click 工具无法触发其绑定的 JS 事件。

**解决方案**：不要通过列表页 inline 按钮发表。始终先点「编辑」进入编辑器页，再从编辑器里点「发表」。

### 图片相关专属陷阱

**陷阱 A：upload_file 上传成功但文字字数显示 0**

如果上传图片后「正文字数」显示 0，说明编辑器不认为图片属于「有效内容」。即使 `<img>` 标签完整（含 `data-imgfileid`），字数为 0 意味着微信的前端校验在「字数」和「图片」两个维度都会拒绝通过。

**解决方法**：删除图片 → 新建一个带文字的段落 → 再从「图片库选择」插入图片。先有文字后有图。

**陷阱 B：重复创建 isNew=1 草稿导致 appmsgid 膨胀**

每次导航到 `?t=media/appmsg_edit_v2&action=edit&isNew=1` 都会生成一个新草稿，即使从来没有保存过。这些空草稿会污染草稿箱列表。草稿箱里标题相同的草稿可能是不同 appmsgid 的副本。

**解决方法**：编辑已有草稿时用编辑 URL（含 appmsgid），不要反复 `isNew=1`。

---

## 错误处理

| 问题 | 处理方式 |
|------|---------|
| Chrome 没连接 | 用 `mcp_chrome_devtools_list_pages()` 检测，未连接则提示用户启动带调试端口的 Chrome |
| 登录态失效 | 截图发给用户，让用户在浏览器里手动扫码 |
| Selector 找不到 | 用 `browser_vision(annotate=True)` 截图定位元素，然后更新 `references/selectors.md` |
| 风控/验证码 | **完全停止自动化**，交给用户手动操作 |
| 「今天已发布过原创」 | 订阅号每天 1 次群发限制，告诉用户改时间或保存草稿 |

---

## 文件清单

```
wechat-mp-publisher/
├── SKILL.md                          # 本文件
├── README.md                         # 用户阅读
├── references/
│   ├── style-guide.md                # 公众号风格规则（标题/钩子/排版）
│   ├── style-moyuan-big-model.md     # 墨圆大模型风格（用户偏好，故障排查叙事）
│   ├── chrome-setup.md               # 启动调试端口 Chrome 的指南
│   ├── selectors.md                  # 公众号编辑器 Selector 登记
│   ├── md-to-mp-html.md             # Markdown → HTML 转换规则
│   └── topic-selection.md            # 选题方法论
└── scripts/
    ├── _browser.py                   # (参考) Playwright 连接逻辑
    ├── _image_upload.py              # (参考) 图片上传逻辑
    ├── test_connection.py            # (参考) CDP 连接测试
    ├── md_to_html.py                 # Markdown → 内联样式 HTML（可实际使用）
    ├── open_editor.py                # (参考) 打开编辑器
    ├── fill_article.py               # (参考) 填标题/正文/摘要
    ├── upload_cover.py               # (参考) 上传封面
    ├── upload_inline_images.py       # (参考) 上传正文配图
    └── publish.py                    # (参考) 发布
```

注：标记为「(参考)」的脚本是基于 Playwright 的实现，已适配为 Chrome DevTools MCP 工具调用，保留作为模式参考。只有 `md_to_html.py`（纯 Python，无浏览器依赖）可直接在 CLI 使用。

---

## 被融合的旧 skill 说明

本 skill 融合了原 `wechat-article-writing` 的以下精华内容：
- 三遍审校流程（内容→风格→细节）
- AI 味检测表（高危句式、书面词汇、套话）
- 敏感词检查（4 大类）
- 原创声明经验（作者字段陷阱、对话框卡死处理）
- 二维码 MEDIA 发送流程
- 配图分布规范
- 已发表文章不可编辑的约束
