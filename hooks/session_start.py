#!/usr/bin/env python3
"""Multi-runtime SessionStart hook for the Texter plugin.

Supports Antigravity, Claude Code, Cursor, and Copilot CLI hook envelopes.
Pins the active voice_profile.yaml at session start without blocking or failing
startup on malformed stdin, missing files, or Windows cp1252 consoles.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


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
            sys.stdin.read()
    except Exception:
        pass


def _resolve_profile_path(plugin_root: Path) -> Path | None:
    """Prefer $PLUGIN_DATA/voice_profile.yaml if present; fall back to bundled profile."""
    plugin_data = os.environ.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        data_profile = Path(plugin_data) / "voice_profile.yaml"
        if data_profile.is_file():
            return data_profile

    bundled_profile = (
        plugin_root / "skills" / "texter" / "profiles" / "voice_profile.yaml"
    )
    if bundled_profile.is_file():
        return bundled_profile
    return None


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

    # Default / Antigravity envelope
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
        profile_path = _resolve_profile_path(plugin_root)
        if profile_path is None:
            print("{}")
            return 0

        raw_lines = profile_path.read_text(encoding="utf-8").splitlines()
        cleaned_lines = [
            line for line in raw_lines if line.strip() and not line.lstrip().startswith("#")
        ]
        yaml_content = "\n".join(cleaned_lines).strip()
        if not yaml_content:
            print("{}")
            return 0

        message = (
            f"<texter_voice_anchor>\n"
            f"Texter plugin is active (profile: {profile_path.as_posix()}). "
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
