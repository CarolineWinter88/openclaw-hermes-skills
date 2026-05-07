# DashScope API 通义万相图生图速查

## 模型列表

| 模型名 | 类型 | 免费额度 | 说明 |
|--------|------|---------|------|
| `wanx2.1-t2i-turbo` | 文生图（快速） | ✅ 有 | 默认推荐，速度快 |
| `wanx2.1-t2i-plus` | 文生图（高清） | ❌ 付费 | 画质更好 |
| `qwen-vl-max` | 视觉理解 | ❌ 付费 | 分析/评分图片，兼容 OpenAI 格式 |

## API 调用坑点

### 通义万相文生图（Wanx2.1）

**必须异步调用！** 同步调用会返回 403 `"current user api does not support synchronous calls"`。

```
✅ 正确: POST + X-DashScope-Async: enable 请求头
❌ 错误: POST 不加 async 头 → 403
```

**完整流程：**

```
Step 1: POST /api/v1/services/aigc/text2image/image-synthesis
  Headers: Authorization: Bearer {key}, Content-Type: application/json, X-DashScope-Async: enable
  Body: {"model": "wanx2.1-t2i-turbo", "input": {"prompt": "..."}, "parameters": {"size": "720*960", "n": 1}}
  → Response: {"output": {"task_id": "xxx", "task_status": "PENDING"}}

Step 2: GET /api/v1/tasks/{task_id}
  Headers: Authorization: Bearer {key}
  → Response: {"output": {"task_status": "RUNNING|SUCCEEDED|FAILED", ...}}
  → 轮询直到 SUCCEEDED, 从 output.results[0].url 获取图片 URL
  → 下载后存本地
```

### 通义千问视觉分析（qwen-vl-max）

**端点和格式：**
- 端点是 `dashscope.aliyuncs.com/compatible-mode/v1/chat/completions`（兼容 OpenAI 格式）
- 图片支持 URL 或 base64，格式为 `{"image": "url_or_base64"}`
- 消息格式：`{"role": "user", "content": [{"text": "..."}, {"image": "..."}]}`

**示例：**
```python
response = requests.post(
    "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    json={
        "model": "qwen-vl-max",
        "messages": [{
            "role": "user",
            "content": [
                {"text": "分析这张图片"},
                {"image": "https://example.com/image.jpg"}
            ]
        }]
    }
)
```

## .env 配置

```
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
