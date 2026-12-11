#!/usr/bin/env python3
"""Run Texter against any OpenAI-compatible chat completions API (stdlib only).

Environment:
  TEXTER_BASE_URL  e.g. http://localhost:11434/v1 or your provider's /v1 address
  TEXTER_MODEL     model name understood by that server
  TEXTER_API_KEY   optional; leave unset for local servers

Your draft and the Texter system prompt are sent to TEXTER_BASE_URL.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

PROMPT_PATH = Path(__file__).resolve().parent / "SYSTEM_PROMPT_SINGLE_FILE.md"
MAX_DRAFT_BYTES = 2 * 1024 * 1024
MAX_REPLY_BYTES = 8 * 1024 * 1024


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects so the API key and draft never reach another address."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


def endpoint(base_url: str) -> str:
    """Validate the base URL and return the chat completions address."""
    parts = urlsplit(base_url)
    local = parts.hostname in ("localhost", "127.0.0.1", "::1")
    if parts.scheme != "https" and not (parts.scheme == "http" and local):
        raise ValueError("TEXTER_BASE_URL must use https (http is allowed for localhost only).")
    if not parts.hostname or parts.username or parts.password:
        raise ValueError("TEXTER_BASE_URL needs a host and must not contain credentials.")
    return base_url.rstrip("/") + "/chat/completions"


def complete(base_url: str, model: str, api_key: str, draft: str) -> str:
    """Send one draft and return the model's reply text."""
    safe = re.sub(r"<(?=\s*/?\s*source_text)", "&lt;", draft, flags=re.IGNORECASE)
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": PROMPT_PATH.read_text(encoding="utf-8")},
            {"role": "user", "content": f"rewrite all\n<source_text>\n{safe}\n</source_text>"},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(endpoint(base_url), json.dumps(payload).encode(), headers)
    handlers: list[urllib.request.BaseHandler] = [_NoRedirect()]
    if urlsplit(base_url).scheme == "http":
        handlers.append(urllib.request.ProxyHandler({}))  # keep localhost traffic local
    with urllib.request.build_opener(*handlers).open(request, timeout=180) as response:
        reply = json.loads(response.read(MAX_REPLY_BYTES))
    content = reply["choices"][0]["message"]["content"]
    if not isinstance(content, str) or not content.strip():
        raise ValueError("The server returned no text.")
    return content


def main() -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Rewrite a draft with Texter.")
    parser.add_argument("--file", type=Path, help="Draft file (default: stdin)")
    args = parser.parse_args()
    base_url = os.environ.get("TEXTER_BASE_URL", "").strip()
    model = os.environ.get("TEXTER_MODEL", "").strip()
    if not base_url or not model:
        print("Set TEXTER_BASE_URL and TEXTER_MODEL first.", file=sys.stderr)
        return 2
    try:
        if args.file:
            with args.file.open("rb") as handle:
                data = handle.read(MAX_DRAFT_BYTES + 1)
        else:
            data = sys.stdin.buffer.read(MAX_DRAFT_BYTES + 1)
        if len(data) > MAX_DRAFT_BYTES:
            raise ValueError("Draft is larger than 2 MB.")
        key = os.environ.get("TEXTER_API_KEY", "").strip()
        print(complete(base_url, model, key, data.decode("utf-8")))
    except (OSError, ValueError, KeyError, IndexError, TypeError,
            http.client.HTTPException) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
