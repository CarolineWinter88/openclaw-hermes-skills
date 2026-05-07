# React-Controlled Form Inputs: Reliable Value Setting

Many Chinese web platforms (WeChat OA backend, Xiaohongshu creator platform, etc.) use React-controlled form inputs. Standard DevTools `fill` and `type_text` tools often fail to trigger React's state updates because they don't dispatch the right synthetic events.

## Problem

- `mcp_chrome_devtools_fill(uid, value)` sets the DOM `value` property but may not trigger React's onChange
- `mcp_chrome_devtools_type_text(text)` types characters but the React state counter doesn't update (shows "0/8" when value is already 3 chars)
- Validation errors persist even with valid data because React's internal state hasn't synced

## Solution: Native Value Setter + Event Dispatch

Use this JavaScript pattern via `mcp_chrome_devtools_evaluate_script`:

```javascript
// 1. Find the input element
const input = document.querySelector('input[placeholder="请输入作者"]');
// Alternative: input[aria-label], input[name], input.className match

// 2. Use the native setter (bypasses React's controlled prop)
const nativeSetter = Object.getOwnPropertyDescriptor(
  window.HTMLInputElement.prototype, 'value'
).set;
nativeSetter.call(input, '及时雨');

// 3. Dispatch synthetic events React listens for
['input', 'change', 'blur', 'keyup'].forEach(eventType => {
  input.dispatchEvent(new Event(eventType, { bubbles: true }));
});

// 4. Verify: check counter element near the input
const parent = input.closest('[class*="weui"]') || input.parentElement;
const counter = parent?.querySelector('[class*="count"]');
// Counter should now show "3/8" instead of "0/8"
```

## Verification

After setting the value:
1. Check the counter display - should reflect new length
2. Check validation error text - should disappear for valid values
3. Try submitting - the form should accept the value

## Pitfalls

- **fill+type_text combo creates duplicates:** If `fill` sets "及时雨" and then `type_text` adds "及时雨" on top, the field gets "及时雨及时雨" (6 chars)
- **Tab/Enter after typing:** Pressing Tab after typing helps trigger React's blur handler
- **Readonly fields:** Some form fields become readonly after value is set (e.g., WeChat 原创「作者」field becomes `<input readonly>` after declaration is confirmed)
- **Chinese input methods:** `type_text` may send IME composition events differently - prefer the native setter approach for CJK text
