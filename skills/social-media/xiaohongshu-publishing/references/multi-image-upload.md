# 小红书多图上传方法

仅在确实需要多张图（多图笔记或多页图文）时使用。

## 流程

### 1. 上传第一张图

```python
# 使用 Chrome DevTools 直接上传第一张图
mcp_chrome_devtools_upload_file(filePath="page_1.png", uid=选择文件按钮)
```

上传后编辑器加载，后续文件 input 变为 `display:none`，无法再直接定位。

### 2. 启动本地 HTTP 服务器

```bash
cd /path/to/images
python3 -c "
import http.server

class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

http.server.HTTPServer(('127.0.0.1', 18766), CORSHandler).serve_forever()
" &
```

> 必须加 CORS 头，否则浏览器跨域拦截。端口随意，不与已有服务冲突即可。

### 3. 在浏览器中批量上传

```javascript
const fileInput = document.querySelector('input[type="file"][accept*="png"][multiple]');
const files = [];

// Fetch each image from local server
for (let i = 1; i <= 6; i++) {
  const resp = await fetch(`http://127.0.0.1:18766/page_${i}.png`);
  const blob = await resp.blob();
  files.push(new File([blob], `page_${i}.png`, { type: 'image/png' }));
}

// Set on the hidden file input
const dt = new DataTransfer();
for (const f of files) dt.items.add(f);

// Use native property setter (React 不监听属性赋值)
const setter = Object.getOwnPropertyDescriptor(
  window.HTMLInputElement.prototype, 'files'
).set;
setter.call(fileInput, dt.files);
fileInput.dispatchEvent(new Event('change', { bubbles: true }));
```

使用 `mcp_chrome_devtools_evaluate_script` 执行上述 JavaScript。

### 4. 验证

编辑器缩略图条上会显示页码标记 `1/N, 2/N, ...`，确认所有图片已加载。

## 注意事项

- `fetch('file:///...')` 会报错，必须通过本地 HTTP 服务器提供图片
- 必须用 `Object.getOwnPropertyDescriptor().set` 原生 setter 而不是 `fileInput.files = dt.files`
- 建议 4-6 张图，小红书最多支持 9 张
