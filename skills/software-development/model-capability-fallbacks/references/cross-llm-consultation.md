# Cross-LLM Consultation via Browser — Full Reference

Use Chrome DevTools MCP to navigate to another AI assistant's web interface and ask it questions for second opinions, specialized analysis, or domain knowledge gaps.

## When to Use

- User asks for a "second opinion" from another AI
- Another model handles the task better (Claude for nuanced reasoning, ChatGPT for creative writing)
- Current agent lacks specific domain knowledge or tools
- Multiple AI perspectives needed for comparison

## Prerequisites

- Chrome DevTools MCP configured and connected
- User has a logged-in session on the target AI platform

## Workflow

### 1. Locate or open the target page
```bash
mcp_chrome_devtools_list_pages()
# Look for: claude.ai, chatgpt.com, gemini.google.com, chat.deepseek.com
```

### 2. Select and start a new chat
```bash
mcp_chrome_devtools_select_page(pageId=<id>, bringToFront=true)
mcp_chrome_devtools_take_snapshot()
# Find "New chat" link/button
mcp_chrome_devtools_click(uid=<new_chat_uid>)
```

### 3. Wait for input box to be ready
```bash
mcp_chrome_devtools_take_snapshot()
# Look for textbox/textarea
```

### 4. Type the question
```bash
mcp_chrome_devtools_fill(uid=<textbox_uid>, value="Your detailed question here")
```

### 5. Submit
```bash
mcp_chrome_devtools_press_key(key="Enter")
```

### 6. Wait for response
```bash
mcp_chrome_devtools_wait_for(
  text=["Claude finished", "finished the response", "Stop response"],
  timeout=120000  # 2 min for complex responses
)
```
If timeout occurs, check status:
```bash
mcp_chrome_devtools_evaluate_script(
  function="() => document.body.innerText.substring(0, 10000)"
)
```

### 7. Extract the response
```bash
# Scroll to bottom to trigger full load
mcp_chrome_devtools_evaluate_script(function="() => { window.scrollTo(0, document.body.scrollHeight); return 'scrolled'; }")
# Take verbose snapshot
mcp_chrome_devtools_take_snapshot(verbose=true)
```

### 8. Summarize for the user with your own commentary

## Platform-Specific Notes

### Claude.ai
- Input textbox: first textbox with "Write your prompt" placeholder
- Web searches by default
- Default model: Sonnet 4.x (user may have different)
- Response indicator: "Claude finished the response" status text
- Chat URL: `https://claude.ai/chat/<uuid>`

### ChatGPT (chatgpt.com)
- Submit via Enter (or send button click)
- Use evaluate_script to find textarea if DOM varies

### DeepSeek Chat
- Similar to ChatGPT interface
- Submit via Enter

## Pitfalls

- **Long responses may timeout** — use 120s+ for heavy analysis
- **Other AI may refuse** — always verify response quality
- **DOM structure changes** — when fill/press_key fails, fall back to evaluate_script to inject text and trigger submit via JS
- **Logged out / CAPTCHA** — check page state before typing
