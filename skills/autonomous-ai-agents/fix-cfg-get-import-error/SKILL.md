---
name: fix-cfg-get-import-error
description: "Troubleshoot and fix ImportError: cannot import name 'cfg_get' from 'hermes_cli.config' — caused by stale .pyc bytecode cache."
version: 1.0.0
author: Xiaoyu (及时雨)
tags: [hermes, troubleshooting, import-error, pyc, bytecode, gateway]
---

# Fix: cfg_get ImportError

## Symptom

Gateway logs (or CLI agent session) show:

```
ImportError: cannot import name 'cfg_get' from 'hermes_cli.config'
  (~/.hermes/hermes-agent/hermes_cli/config.py)
```

## Root Cause

Stale or corrupted Python bytecode cache (`.pyc` files). The `cfg_get` function exists in the source `config.py` but was omitted from a partially-written `.pyc` cache file, typically caused by:

- Process being killed mid-compilation
- Concurrent write to cache directory (multiple Hermes processes)
- Filesystem timing issues

## Detection

Check if `.pyc` is newer than source `.py`:

```bash
ls -la /path/to/hermes-agent/hermes_cli/config.py
ls -la /path/to/hermes-agent/hermes_cli/__pycache__/config.cpython-*.pyc
```

If `.pyc` is newer than `.py` with different file size, it's likely corrupt.

## Fix Steps

```bash
# 1. Clear stale __pycache__ for the affected modules
find /path/to/hermes-agent \
  -name "__pycache__" \
  \( -path "*/hermes_cli/*" -o -path "*/tools/*" -o -path "*/gateway/*" -o -path "*/run_agent*" \) \
  -exec rm -rf {} +

# 2. Restart gateway
hermes gateway restart

# 3. Verify no new errors
sleep 3 && grep "Agent error" ~/.hermes/logs/gateway.log | tail -3
```

## Prevention

- When restarting gateway, use `hermes gateway run --replace` to kill old process first
- Avoid multiple concurrent Hermes instances that share the same venv/codebase
- If the error persists, also clear root-level `__pycache__`: `find /path/to/hermes-agent -name "__pycache__" -exec rm -rf {} +`
