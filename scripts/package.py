#!/usr/bin/env python3
"""Build the root SKILL.md, the per-app folders under downloads/, and universal/ (zips only).

Edit the sources (skills/texter/, adapters/, plugin files), then run this script.
Never edit downloads/ or the root SKILL.md by hand.
"""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "texter"
PROMPT = ROOT / "adapters" / "SYSTEM_PROMPT_SINGLE_FILE.md"

MANUAL_CHECK = (
    "   - Before delivering, check by reading: zero `hard_bans` hits, varied sentence lengths, "
    "zero Region × Register spelling bleed, zero contractions in `Academic`, zero invisible "
    "AI marks, and zero silent OCR guesses.\n\n"
)


def _skill_files(scripts: bool = True) -> dict[str, bytes]:
    suffixes = {".md", ".py"} if scripts else {".md"}
    return {
        p.relative_to(SKILL).as_posix(): p.read_bytes()
        for p in sorted(SKILL.rglob("*"))
        if p.is_file() and not p.is_symlink() and p.suffix in suffixes
    }


def _gemini_files() -> dict[str, bytes]:
    """Instruction-only skill: Gemini web chat cannot run bundled scripts."""
    files = _skill_files(scripts=False)
    text = files["SKILL.md"].decode("utf-8")
    text, count = re.subn(
        r"   - When shell execution is available.*?(?=## 5\.)", lambda _: MANUAL_CHECK,
        text, flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("SKILL.md audit step moved; update scripts/package.py")
    files["SKILL.md"] = text.replace("Deterministic Audit", "Final Check").encode("utf-8")
    matrix = "references/region-register-matrix.md"
    files[matrix] = files[matrix].replace(b"run `audit_draft.py` on", b"re-read")
    guide = "references/diagnostic.md"
    files[guide] = files[guide].replace(b"and run `audit_draft.py`.", b"and check it by reading.")
    return files


def _root_skill() -> bytes:
    """One self-contained file that can be dragged into an app on its own."""
    head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
    return f"---\n{head}---\n\n{PROMPT.read_text(encoding='utf-8')}".encode("utf-8")


def _antigravity_files() -> dict[str, bytes]:
    files = {f"skills/texter/{name}": data for name, data in _skill_files().items()}
    for name in ("plugin.json", "rules/texter-voice.md", "assets/logo.svg", "LICENSE", "NOTICE.md"):
        files[name] = (ROOT / name).read_bytes()
    return files


def build_plan() -> dict[str, tuple[dict[str, bytes], str, dict[str, bytes]]]:
    """Map app name to (folder contents, folder prefix inside the zip, loose extras)."""
    prompt = {"instructions.md": PROMPT.read_bytes()}
    return {
        "claude": (_skill_files(), "texter/", {}),
        "gemini-web": (_gemini_files(), "", {}),
        "antigravity": (_antigravity_files(), "texter/", {}),
        "chatgpt": (_skill_files(), "texter/", prompt),
        "others": (_skill_files(), "texter/", prompt),
    }


def _write_zip(target: Path, files: dict[str, bytes], prefix: str) -> None:
    with zipfile.ZipFile(target, "w") as archive:
        for name, data in sorted(files.items()):
            # Fixed timestamp, so rebuilding unchanged sources gives identical files.
            info = zipfile.ZipInfo(prefix + name, (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            archive.writestr(info, data, zipfile.ZIP_DEFLATED)


def main() -> int:
    """Rebuild all downloads; refuse to bundle a calibrated profile."""
    profile = (SKILL / "references" / "voice-profile.md").read_text(encoding="utf-8")
    if not re.search(r"^\s*calibration_status:\s*uncalibrated\b", profile, re.MULTILINE):
        print("Refusing to package: voice-profile.md is calibrated and may hold personal data.")
        return 1
    plan = build_plan()
    downloads = ROOT / "downloads"
    universal = ROOT / "universal"
    shutil.rmtree(downloads, ignore_errors=True)
    shutil.rmtree(universal, ignore_errors=True)
    universal.mkdir()
    for app, (files, prefix, extras) in plan.items():
        folder = downloads / app
        for name, data in {**{f"texter/{n}": d for n, d in files.items()}, **extras}.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(data)
        _write_zip(folder / f"texter-{app}.zip", files, prefix)
        shutil.copyfile(folder / f"texter-{app}.zip", universal / f"texter-{app}.zip")
        print(f"Wrote downloads/{app}/")
    (ROOT / "SKILL.md").write_bytes(_root_skill())
    print("Wrote SKILL.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
