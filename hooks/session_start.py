#!/usr/bin/env python3
"""Multi-runtime SessionStart hook for the Texter plugin.

Supports Antigravity, Claude Code, Cursor, and Copilot CLI hook envelopes.
Hardened against oversized profiles, tag breakout, control characters, and
local OS username/path leakage.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

MAX_PROFILE_BYTES = 8192
FENCE_RE = re.compile(r"`{3,}")


def _configure_utf8_stdio() -> None:
    """Ensure stdout/stderr never crash on Unicode characters on Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _drain_stdin() -> None:
    """Read and discard hook stdin payload when non-interactive."""
    try:
        if not sys.stdin.isatty():
            sys.stdin.read(65536)
    except Exception:
        pass


def _resolve_profile_source(plugin_root: Path) -> tuple[Path, str] | None:
    """Prefer $PLUGIN_DATA override; fall back to bundled voice-profile.md or .yaml."""
    candidates: list[tuple[Path, str]] = []
    plugin_data = os.environ.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        data_dir = Path(plugin_data)
        candidates.extend([
            (data_dir / "voice-profile.md", "plugin_data"),
            (data_dir / "voice_profile.yaml", "plugin_data"),
        ])

    candidates.extend([
        (plugin_root / "skills" / "texter" / "references" / "voice-profile.md", "bundled"),
        (plugin_root / "skills" / "texter" / "profiles" / "voice_profile.yaml", "bundled"),
    ])
    for candidate, label in candidates:
        if candidate.is_file():
            return candidate, label
    return None


def _sanitize_yaml_content(raw_text: str) -> str:
    """Strip fence breakouts, tag breakouts, and non-printable control characters."""
    # Drop control characters first so they cannot hide a fence from the next step.
    cleaned = "".join(
        ch for ch in raw_text if ch in ("\n", "\t") or (ord(ch) >= 32 and ord(ch) != 127)
    )
    # Replace rather than delete: deleting can splice a new tag from the leftovers.
    cleaned = FENCE_RE.sub("'", cleaned).replace("<", "\u2039")
    lines = [
        line
        for line in cleaned.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    return "\n".join(lines).strip()


def _extract_yaml_content(profile_path: Path) -> str:
    """Read bounded profile text and extract sanitized YAML lines."""
    with profile_path.open("rb") as handle:
        raw_bytes = handle.read(MAX_PROFILE_BYTES)
    raw_text = raw_bytes.decode("utf-8", errors="replace")
    if profile_path.suffix.lower() == ".md":
        match = re.search(r"```yaml\s*\n(.*?)\n```", raw_text, re.DOTALL | re.IGNORECASE)
        if match:
            raw_text = match.group(1)
    return _sanitize_yaml_content(raw_text)


def _build_envelope(message: str) -> dict[str, object]:
    """Build the JSON response matching the active host runtime."""
    if os.environ.get("CURSOR_PLUGIN_ROOT", "").strip():
        return {"additional_context": message}

    if (
        os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip()
        and not os.environ.get("COPILOT_CLI", "").strip()
    ):
        return {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": message,
            }
        }

    if os.environ.get("COPILOT_CLI", "").strip():
        return {"additionalContext": message}

    return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}


def main() -> int:
    """Emit SessionStart JSON injecting the pinned Voice State Block."""
    _configure_utf8_stdio()
    _drain_stdin()
    try:
        plugin_root_env = (
            os.environ.get("PLUGIN_ROOT", "").strip()
            or os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip()
            or os.environ.get("CURSOR_PLUGIN_ROOT", "").strip()
        )
        plugin_root = (
            Path(plugin_root_env)
            if plugin_root_env
            else Path(__file__).resolve().parent.parent
        )
        resolved = _resolve_profile_source(plugin_root)
        if resolved is None:
            print("{}")
            return 0

        profile_path, source_label = resolved
        yaml_content = _extract_yaml_content(profile_path)
        if not yaml_content:
            print("{}")
            return 0

        message = (
            f"<texter_voice_anchor>\n"
            f"Texter plugin is active (profile: {source_label}). "
            f"Activate the `texter` skill when humanizing, proofreading, predicting next "
            f"sentences, or parsing handwritten OCR notes. Keep this Voice State Block pinned:\n"
            f"```yaml\n{yaml_content}\n```\n"
            f"</texter_voice_anchor>"
        )
        payload = _build_envelope(message)
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    except Exception:
        print("{}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
