#!/usr/bin/env python3
"""Build texter.skill and downloads/texter-gemini-upload.zip from skills/texter/."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "texter"


def main() -> int:
    """Package only .md and .py files; refuse to bundle a calibrated profile."""
    profile = (SKILL / "references" / "voice-profile.md").read_text(encoding="utf-8")
    if not re.search(r"^\s*calibration_status:\s*uncalibrated\b", profile, re.MULTILINE):
        print("Refusing to package: voice-profile.md is calibrated and may hold personal data.")
        return 1
    files = sorted(
        p for p in SKILL.rglob("*")
        if p.is_file() and not p.is_symlink() and p.suffix in {".md", ".py"}
    )
    (ROOT / "downloads").mkdir(exist_ok=True)
    for target in (ROOT / "texter.skill", ROOT / "downloads" / "texter-gemini-upload.zip"):
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.relative_to(SKILL).as_posix())
        print(f"Wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
