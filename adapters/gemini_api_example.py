#!/usr/bin/env python3
"""Runnable Gemini 4 Interactions API example for Texter.

Requires:
  pip install -U google-genai>=3.5.0
  export GEMINI_API_KEY="your-api-key"
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Any


def _load_audit_runner(plugin_root: Path) -> Any:
    """Import run_audit from skills/texter/scripts/audit_draft.py without package setup."""
    audit_path = plugin_root / "skills" / "texter" / "scripts" / "audit_draft.py"
    spec = importlib.util.spec_from_file_location("texter_audit_draft", audit_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load auditor at {audit_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.run_audit


def main() -> int:
    """Humanize a draft via Gemini 4 Interactions API and verify with audit_draft.py."""
    try:
        from google import genai
    except ImportError:
        print("Install the official SDK first: pip install -U 'google-genai>=3.5.0'")
        return 1

    if not os.environ.get("GEMINI_API_KEY"):
        print("Set GEMINI_API_KEY in your environment before running this script.")
        return 1

    plugin_root = Path(__file__).resolve().parent.parent
    system_prompt_path = plugin_root / "adapters" / "SYSTEM_PROMPT_SINGLE_FILE.md"
    profile_path = plugin_root / "skills" / "texter" / "references" / "voice-profile.md"

    system_instruction = system_prompt_path.read_text(encoding="utf-8")
    run_audit = _load_audit_runner(plugin_root)

    client = genai.Client()
    # Set TEXTER_DISABLE_STORAGE=1 to opt out of server-side interaction storage
    # (`store=False` is recommended for single-turn confidential drafts; `store=True`
    # is required when chaining turns via previous_interaction_id).
    store_interactions = os.environ.get("TEXTER_DISABLE_STORAGE", "").strip() != "1"

    draft_to_humanize = (
        "Humanize this in Editorial register, PK-UK-Hybrid region:\n\n"
        "<source_text>\n"
        "In today's fast-paced world, companies must delve into how they organize "
        "team behavior — a crucial lever for growth — because it's not just about "
        "tools, it's about mindset.\n"
        "</source_text>"
    )

    # Turn 1: Interactions API (system_instruction is interaction-scoped).
    turn1 = client.interactions.create(
        model="gemini-4-hydrogen",
        system_instruction=system_instruction,
        input=draft_to_humanize,
        store=store_interactions,
    )
    print("=== Turn 1 (Humanized Draft) ===")
    print(turn1.output_text)

    audit_report = run_audit(
        text=turn1.output_text or "",
        profile_path=profile_path,
        register_override="Editorial",
        region_override="PK-UK-Hybrid",
    )
    print("\n=== Deterministic Audit ===")
    print(audit_report)

    if not store_interactions:
        return 0

    # Turn 2: Stateful follow-up with previous_interaction_id (requires store=True).
    # Re-specify system_instruction on every turn because it is interaction-scoped.
    turn2 = client.interactions.create(
        model="gemini-4-hydrogen",
        system_instruction=system_instruction,
        previous_interaction_id=turn1.id,
        input="what next?",
    )
    print("\n=== Turn 2 (what next?) ===")
    print(turn2.output_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
