#!/usr/bin/env python3
"""Generate Xiaohongshu cover image via DashScope 通义万相 API.
Usage:
  python3 generate-xhs-image.py --prompt "..." --output /path/to/output.png
  python3 generate-xhs-image.py --prompt "..." --output out.png --model wanx2.1-t2i-plus
"""
import urllib.request, json, sys, os, time, re, argparse

def get_api_key():
    env_path = os.path.expanduser("~/.hermes/.env")
    with open(env_path) as f:
        for line in f:
            if re.match(r'^\s*DASHSCOPE_API_KEY=', line):
                return line.strip().split('=', 1)[1]
    raise ValueError("DASHSCOPE_API_KEY not found in ~/.hermes/.env")

def main():
    parser = argparse.ArgumentParser(description="Generate XHS cover via 通义万相")
    parser.add_argument("--prompt", required=True, help="Image prompt in Chinese")
    parser.add_argument("--output", default="/tmp/xhs_cover.png", help="Output path")
    parser.add_argument("--model", default="wanx2.1-t2i-turbo", 
                        choices=["wanx2.1-t2i-turbo", "wanx2.1-t2i-plus"],
                        help="Model: turbo=fast/free, plus=HD/paid")
    parser.add_argument("--size", default="720*960", help="Image size W*H, default 720*960")
    args = parser.parse_args()

    api_key = get_api_key()
    print(f"[1/3] Submitting to {args.model}...")

    payload = json.dumps({
        "model": args.model,
        "input": {"prompt": args.prompt},
        "parameters": {"size": args.size, "n": 1}
    }).encode('utf-8')

    req = urllib.request.Request(
        "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable"  # REQUIRED for async API
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())
        task_id = result.get("output", {}).get("task_id", "")
        if not task_id:
            raise RuntimeError(f"No task_id: {result}")
        print(f"     Task ID: {task_id}")

    # Poll
    print(f"[2/3] Waiting for generation...")
    for i in range(30):
        time.sleep(2)
        poll_req = urllib.request.Request(
            f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        with urllib.request.urlopen(poll_req) as poll_resp:
            poll_result = json.loads(poll_resp.read())
            status = poll_result.get("output", {}).get("task_status", "")
            if status == "SUCCEEDED":
                img_url = poll_result["output"]["results"][0]["url"]
                break
            elif status == "FAILED":
                raise RuntimeError(f"Generation failed: {poll_result.get('output', {}).get('message', 'unknown')}")
            print(f"     {status}... ({i+1}s)")
    else:
        raise TimeoutError("Generation did not complete within 60s")

    # Download
    print(f"[3/3] Downloading...")
    img_req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(img_req) as img_resp:
        img_data = img_resp.read()

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(img_data)

    print(f"     Saved: {args.output} ({len(img_data)} bytes)")
    return args.output

if __name__ == "__main__":
    main()
