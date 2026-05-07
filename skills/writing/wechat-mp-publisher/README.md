# 公众号风格化与自动发布(wechat-mp-publisher)

通过 Chrome 自动化把素材改写成公众号风格,并自动登录公众号后台完成排版和发布。

## 三个独立可用的环节

```
   素材/草稿              已是公众号风格            草稿已就绪
       │                        │                       │
       ▼                        ▼                       ▼
  Step 1 改写        →    Step 2 排版上传    →    Step 3 发布
  (style-guide)           (open + fill)         (publish)
```

每步都可以单独跑,不一定走完整流程。

## 第一次使用

### 1. 启动带远程调试端口的 Chrome

**macOS**:完全退出 Chrome 后:
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=9222 \
  --user-data-dir="$HOME/.chrome-mp-profile"
```

**Windows / Linux** 看 `references/chrome-setup.md`。

### 2. 在新启动的 Chrome 里手动扫码登录公众号

打开 `https://mp.weixin.qq.com/`,扫码。这个登录态会保存在 `--user-data-dir` 指定的目录里,以后不用再扫。

### 3. 安装依赖

```bash
pip install playwright markdown beautifulsoup4 requests --break-system-packages
```

### 4. 测试连接

```bash
python scripts/test_connection.py
```

看到 `🎉 连接和登录态都正常` 就 OK 了。

## 日常使用

```bash
# 1. 改写(让 Claude 直接调用本 skill 做这一步)
#    输出 markdown 文件,比如 /tmp/draft.md

# 2. Markdown → 公众号 HTML
python scripts/md_to_html.py /tmp/draft.md --out /tmp/content.json

# 3. 打开编辑器
python scripts/open_editor.py

# 4. 填充 + 保存草稿(此时正文里图是占位符)
python scripts/fill_article.py --content /tmp/content.json --save-draft \
       --screenshot /tmp/preview.png

# 5. 上传封面
python scripts/upload_cover.py --image /tmp/cover.jpg

# 6. 上传正文配图(模式 A:替换占位符)
python scripts/upload_inline_images.py \
       --content /tmp/content.json \
       --images /tmp/img1.jpg /tmp/img2.jpg

# 7. 因为模式 A 会改写 content.json,需要重填一次正文
python scripts/fill_article.py --content /tmp/content.json --save-draft

# 8. 发布(默认安全模式,只打开对话框)
python scripts/publish.py
# 真的要让脚本点最终确认:
python scripts/publish.py --confirm yes
```

## 重要约束

1. **公众号有强风控**,不要尝试自动扫码、自动滑块、自动验证。这些 skill 一律交给用户手动操作。
2. **每天群发限制**:订阅号每天 1 次,服务号每月 4 次。超额会失败。
3. **外链限制**:普通号正文里的外链不会跳转,本 skill 会自动转成"阅读原文"或脚注。
4. **图片必须先上传到素材库**,不能直接引用外网图片(会被替换为空)。

## 失效自愈

公众号 DOM 经常变。Selector 失效时:

1. 看 `references/selectors.md`,按"兜底策略"找当前可用的
2. 找到后更新 `selectors.md`,把失效的注释掉(保留历史)
3. 严重的话,让 Claude 帮你看截图反向定位

## 文件清单

```
wechat-mp-publisher/
├── SKILL.md                       # Claude 触发时读这个
├── README.md                      # 用户读这个
├── references/
│   ├── style-guide.md             # 公众号风格规则(标题/钩子/排版)
│   ├── chrome-setup.md            # 怎么启动调试端口的 Chrome
│   ├── selectors.md               # 公众号编辑器 selector 登记
│   └── md-to-mp-html.md           # Markdown → HTML 转换规则
└── scripts/
    ├── _browser.py                # 公用连接逻辑
    ├── _image_upload.py           # 公用图片上传逻辑(封面/正文共享)
    ├── test_connection.py         # 测试 CDP 和登录态
    ├── md_to_html.py              # Markdown → 内联样式 HTML
    ├── open_editor.py             # 打开"新的创作"
    ├── fill_article.py            # 填标题/作者/正文/摘要,可选保存草稿
    ├── upload_cover.py            # 上传封面图
    ├── upload_inline_images.py    # 上传正文配图(支持替换占位符)
    └── publish.py                 # 发布(默认安全模式)
```
