---
name: model-capability-fallbacks
description: "Compensate for model/provider limitations: analyze images without vision API, consult other LLMs via browser for second opinions, and work around provider-specific gaps."
version: 1.0.0
author: Hermes Agent
tags: [fallback, vision, ocr, pixel-analysis, cross-llm, provider, workaround]
related_skills: [chrome-devtools-web-automation]
---

# Model Capability Fallbacks

When the current LLM provider lacks a needed capability (vision, specialized reasoning, domain knowledge), use these fallback strategies to compensate using available tools.

## Strategy 1: Image Analysis Without Vision API

When the provider doesn't support `image_url`/multimodal inputs (e.g., deepseek-v4-flash, text-only models), use a multi-layered fallback.

### Layer 1: Quick Metadata Check
```bash
python3 -c "
from PIL import Image
img = Image.open('<path>')
print(f'Size: {img.size}, Mode: {img.mode}, Format: {img.format}')
"
```

### Layer 2: Browser Vision (if available)
```bash
browser_navigate(url="file://<absolute_path>")
browser_vision(question="Describe this image in detail")
```
If browser_vision fails with vision/model errors, proceed.

### Layer 3: Pixel Sampling via Browser Console
Extract color information from the image using canvas:
```javascript
// Average color
var img=document.querySelector('img');
var c=document.createElement('canvas');
c.width=img.naturalWidth; c.height=img.naturalHeight;
var ctx=c.getContext('2d');
ctx.drawImage(img,0,0);
var d=ctx.getImageData(0,0,c.width,c.height).data;
var r=0,g=0,b=0;
for(var i=0;i<d.length;i+=4){r+=d[i];g+=d[i+1];b+=d[i+2]}
var n=d.length/4;
'avg: rgb('+Math.round(r/n)+','+Math.round(g/n)+','+Math.round(b/n)+')'
```

```javascript
// Corner + center colors
// See references/image-analysis.md for full script
var sample=function(x,y){var i=(y*w+x)*4;return [d[i],d[i+1],d[i+2]];};
```

```javascript
// Dominant color clusters (quantized 8x8 from 82x82)
// See references/image-analysis.md for full script
```

### Layer 4: OCR (if text might be present)
```bash
pip3 install Pillow pytesseract
brew install tesseract tesseract-lang
python3 -c "
import pytesseract
from PIL import Image
img = Image.open('<path>')
text = pytesseract.image_to_string(img, lang='eng+chi_sim')
print(text or '(no text detected)')
"
```

### Layer 5: Deep Pixel Analysis
Grid analysis (3x3 cells) and ASCII art grid (20x20) to infer layout:
```python
from PIL import Image
img = Image.open('<path>')
w, h = img.size
for cy in range(3):
    for cx in range(3):
        region = img.crop((cx*w//3, cy*h//3, (cx+1)*w//3, (cy+1)*h//3))
        colors = region.getcolors(maxcolors=10000)
        if colors:
            colors.sort(reverse=True, key=lambda c: c[0])
            print(f'cell_{cy}_{cx}:', [(c[0], c[1][:3]) for c in colors[:3]])
```

### Layer 6: Ask the User
When all automated analysis fails, summarize what you've learned and ask the user to describe the image.

## Strategy 2: Cross-LLM Consultation via Browser

When you need a second opinion, specialized analysis from a different model, or lack domain knowledge, consult another AI assistant through its web interface.

### Prerequisites
- Chrome DevTools MCP connected
- User has a logged-in session to the target AI platform (Claude.ai, ChatGPT, etc.)

### Workflow
1. **Locate the target page** — `mcp_chrome_devtools_list_pages()`, look for claude.ai / chatgpt.com / gemini.google.com
2. **Navigate to a new chat** — Select the page, click "New chat"
3. **Type & submit the question** — `fill()` the input, then `press_key(key="Enter")`
4. **Wait for response** — `mcp_chrome_devtools_wait_for(text=["Claude finished", "finished the response"], timeout=120000)`
5. **Extract the response** — `evaluate_script` to get text, or `take_snapshot(verbose=true)`
6. **Summarize for the user** — Add your own commentary/context

### Platform-Specific Notes
| Platform | Input selector | Submit | Response indicator |
|----------|---------------|--------|-------------------|
| Claude.ai | First textbox with "Write your prompt" | Enter | "Claude finished the response" |
| ChatGPT | Find textarea via evaluate_script | Enter or send button | Varies |
| DeepSeek Chat | Similar to ChatGPT | Enter | Varies |

### When to Use This
- User asks for a "second opinion" from another AI
- Another model is known to handle the task better (Claude for nuance, ChatGPT for creative)
- Current agent lacks specific domain knowledge
- Multiple AI perspectives needed for comparison

## References in This Skill

| File | Content |
|------|---------|
| `references/image-analysis-without-vision.md` | Full pixel sampling scripts, advanced OCR setup, 20x20 ASCII grid generation |
| `references/cross-llm-consultation.md` | Full cross-LLM browser consultation workflow with platform-specific DOM details |
