#!/usr/bin/env python3
"""Deterministic draft auditor for the Texter skill.

Pure Python 3 standard library implementation (no PyYAML or third-party deps).
Checks drafts against voice_profile.yaml constraints and 2D Region x Register rules.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
from pathlib import Path
from typing import Any


VALID_REGISTERS = ("Casual", "Editorial", "Academic", "Strategy")
VALID_REGIONS = ("US", "UK", "PK-UK-Hybrid")
MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_PROFILE_BYTES = 64 * 1024

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
DOUBLE_QUOTED_RE = re.compile(r'"[^"\n]*"|“[^“”\n]*”')
CLICHE_RE = re.compile(
    r"\b(?:it['’]?s\s+)?not\s+(?:just|only)\b[^.!?\n]{1,80}[,;—-]\s*(?:it['’]?s|it\s+is)\b",
    re.IGNORECASE,
)

# Curated unambiguous US <-> UK spelling pairs (base forms + common inflections).
US_TO_UK_BASES: list[tuple[str, str]] = [
    ("analyze", "analyse"),
    ("behavior", "behaviour"),
    ("behaviors", "behaviours"),
    ("behavioral", "behavioural"),
    ("canceled", "cancelled"),
    ("canceling", "cancelling"),
    ("catalog", "catalogue"),
    ("center", "centre"),
    ("centers", "centres"),
    ("centered", "centred"),
    ("color", "colour"),
    ("colors", "colours"),
    ("colored", "coloured"),
    ("coloring", "colouring"),
    ("defense", "defence"),
    ("emphasize", "emphasise"),
    ("emphasized", "emphasised"),
    ("emphasizing", "emphasising"),
    ("favor", "favour"),
    ("favors", "favours"),
    ("favored", "favoured"),
    ("favorable", "favourable"),
    ("favorite", "favourite"),
    ("favorites", "favourites"),
    ("flavor", "flavour"),
    ("flavors", "flavours"),
    ("honor", "honour"),
    ("honors", "honours"),
    ("honored", "honoured"),
    ("humor", "humour"),
    ("labor", "labour"),
    ("labors", "labours"),
    ("maximize", "maximise"),
    ("maximized", "maximised"),
    ("maximizing", "maximising"),
    ("minimize", "minimise"),
    ("minimized", "minimised"),
    ("minimizing", "minimising"),
    ("modeling", "modelling"),
    ("modeled", "modelled"),
    ("neighbor", "neighbour"),
    ("neighbors", "neighbours"),
    ("neighborhood", "neighbourhood"),
    ("offense", "offence"),
    ("optimize", "optimise"),
    ("optimized", "optimised"),
    ("optimizing", "optimising"),
    ("organization", "organisation"),
    ("organizations", "organisations"),
    ("organize", "organise"),
    ("organized", "organised"),
    ("organizes", "organises"),
    ("organizing", "organising"),
    ("prioritize", "prioritise"),
    ("prioritized", "prioritised"),
    ("prioritizes", "prioritises"),
    ("prioritizing", "prioritising"),
    ("realize", "realise"),
    ("realized", "realised"),
    ("realizes", "realises"),
    ("realizing", "realising"),
    ("recognize", "recognise"),
    ("recognized", "recognised"),
    ("recognizes", "recognises"),
    ("recognizing", "recognising"),
    ("summarize", "summarise"),
    ("summarized", "summarised"),
    ("summarizing", "summarising"),
    ("theater", "theatre"),
    ("traveling", "travelling"),
    ("traveled", "travelled"),
    ("utilize", "utilise"),
    ("utilized", "utilised"),
    ("utilizing", "utilising"),
    ("visualize", "visualise"),
    ("visualized", "visualised"),
    ("visualizing", "visualising"),
]

# Inflections the base list lacks. "analyses" is left out of the reverse direction
# because it is also the US plural of "analysis".
EXTRA_US_TO_UK = [
    (us + suffix, uk + suffix)
    for us, uk in (("analyz", "analys"), ("summariz", "summaris"), ("emphasiz", "emphasis"),
                   ("maximiz", "maximis"), ("minimiz", "minimis"), ("optimiz", "optimis"),
                   ("utiliz", "utilis"), ("visualiz", "visualis"))
    for suffix in ("ed", "es", "ing")
]


ACADEMIC_CONTRACTIONS = (
    "don't",
    "can't",
    "won't",
    "it's",
    "isn't",
    "aren't",
    "wasn't",
    "weren't",
    "they're",
    "we're",
    "you're",
    "doesn't",
    "didn't",
    "haven't",
    "hasn't",
    "wouldn't",
    "couldn't",
    "shouldn't",
    "i'm",
    "let's",
    "he's",
    "she's",
    "that's",
    "there's",
    "here's",
    "who's",
    "what's",
    "i've",
    "we've",
    "they've",
    "you've",
    "i'll",
    "we'll",
    "they'll",
    "you'll",
    "i'd",
    "we'd",
    "they'd",
    "you'd",
    "hadn't",
    "mustn't",
)

INVISIBLE_MARKS: dict[str, str] = {
    "\u200b": "ZERO_WIDTH_SPACE (U+200B)",
    "\u200c": "ZERO_WIDTH_NON_JOINER (U+200C)",
    "\u200d": "ZERO_WIDTH_JOINER (U+200D)",
    "\ufeff": "BOM_ZERO_WIDTH_NBSP (U+FEFF)",
    "\u00ad": "SOFT_HYPHEN (U+00AD)",
}

ABBREVIATIONS = (
    "e.g.",
    "i.e.",
    "etc.",
    "vs.",
    "dr.",
    "mr.",
    "mrs.",
    "ms.",
    "prof.",
    "sr.",
    "jr.",
    "u.s.",
    "u.k.",
    "fig.",
    "eq.",
    "no.",
    "al.",
)
ABBREVIATION_RES = [
    re.compile(rf"(?i)\b{re.escape(abbr)}") for abbr in ABBREVIATIONS
]
ACADEMIC_CONTRACTION_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(c) for c in ACADEMIC_CONTRACTIONS) + r")\b",
    re.IGNORECASE,
)


def _strip_yaml_comment_and_quotes(raw_val: str) -> Any:
    """Parse a scalar YAML value without external libraries."""
    in_single = False
    in_double = False
    cleaned_chars: list[str] = []
    for idx, ch in enumerate(raw_val):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or raw_val[idx - 1].isspace():
                break
        cleaned_chars.append(ch)
    val = "".join(cleaned_chars).strip()
    if (val.startswith('"') and val.endswith('"')) or (
        val.startswith("'") and val.endswith("'")
    ):
        return val[1:-1]
    lower = val.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    return val


def _read_bounded_text(path: Path, max_bytes: int, label: str) -> str:
    """Read UTF-8 text from path while enforcing a hard byte size limit."""
    if not path.is_file():
        raise ValueError(f"{label} is not a regular file: {path}")
    with path.open("rb") as handle:
        data = handle.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"{label} exceeds max allowed size ({max_bytes} bytes): {path}")
    return data.decode("utf-8")


def _extract_yaml_lines(path: Path) -> list[str]:
    """Read YAML lines directly from .yaml or from a fenced ```yaml block in .md."""
    raw_text = _read_bounded_text(path, MAX_PROFILE_BYTES, "Profile file")
    if path.suffix.lower() == ".md":
        match = re.search(r"```yaml\s*\n(.*?)\n```", raw_text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).splitlines()
    return raw_text.splitlines()


def _parse_flow_mapping(raw_val: str) -> dict[str, Any]:
    """Parse a single-line YAML flow mapping like { key: val, ... }."""
    inner = raw_val.strip()[1:-1].strip()
    result: dict[str, Any] = {}
    if not inner:
        return result
    for pair in inner.split(","):
        if ":" not in pair:
            continue
        k, v = pair.split(":", 1)
        result[k.strip()] = _strip_yaml_comment_and_quotes(v.strip())
    return result


def parse_voice_profile(path: Path) -> dict[str, Any]:
    """Parse needed fields from voice-profile.md or voice_profile.yaml using stdlib only."""
    profile: dict[str, Any] = {
        "default_region": "PK-UK-Hybrid",
        "active_register": "Editorial",
        "hard_bans": [],
        "sub_profiles": {},
    }
    if not path.is_file():
        return profile

    lines = _extract_yaml_lines(path)
    section_stack: list[tuple[int, str]] = []
    current_list_key: str | None = None
    current_list_indent: int = -1

    for raw_line in lines:
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()

        if stripped.startswith("- "):
            if current_list_key == "hard_bans" and indent >= current_list_indent:
                item = _strip_yaml_comment_and_quotes(stripped[2:])
                if isinstance(item, str) and item:
                    profile["hard_bans"].append(item)
            continue

        current_list_key = None
        while section_stack and section_stack[-1][0] >= indent:
            section_stack.pop()

        if ":" not in stripped:
            continue

        key, rest = stripped.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if key == "hard_bans" and rest.startswith("["):
            flow = _strip_yaml_comment_and_quotes(rest)
            if isinstance(flow, str) and flow.endswith("]"):
                for quoted_d, quoted_s, bare in re.findall(r""""([^"]*)"|'([^']*)'|([^,\[\]"']+)""", flow):
                    item = (quoted_d or quoted_s or bare).strip()
                    if item:
                        profile["hard_bans"].append(item)
                continue

        if not rest:
            section_stack.append((indent, key))
            if key == "hard_bans":
                current_list_key = "hard_bans"
                current_list_indent = indent
            elif len(section_stack) >= 2 and section_stack[-2][1] == "sub_profiles":
                profile["sub_profiles"].setdefault(key, {})
            continue

        path_keys = [name for _, name in section_stack]
        if (
            rest.startswith("{")
            and rest.endswith("}")
            and path_keys == ["voice_profile", "sub_profiles"]
        ):
            profile["sub_profiles"][key] = _parse_flow_mapping(rest)
            continue

        val = _strip_yaml_comment_and_quotes(rest)

        if path_keys == ["voice_profile"]:
            if key in ("default_region", "active_register"):
                profile[key] = str(val)
        elif (
            len(path_keys) == 3
            and path_keys[0] == "voice_profile"
            and path_keys[1] == "sub_profiles"
        ):
            sub_name = path_keys[2]
            profile["sub_profiles"].setdefault(sub_name, {})[key] = val

    return profile


def check_hard_bans(text: str, hard_bans: list[str]) -> list[str]:
    """Check banned phrases and the 'not just X, it's Y' rhetorical template."""
    hits: list[str] = []
    lowered = text.lower()
    normalized_quotes = lowered.replace("’", "'")

    for ban in hard_bans:
        ban_clean = ban.strip()
        if not ban_clean:
            continue
        if "x" in ban_clean.lower() and "not just" in ban_clean.lower():
            if CLICHE_RE.search(text):
                hits.append(ban_clean)
            continue

        escaped = re.escape(ban_clean.lower())
        if re.match(r"^[a-z0-9]", ban_clean.lower()) and re.search(r"[a-z0-9]$", ban_clean.lower()):
            if ban_clean.isalpha():
                word = ban_clean.lower()
                stem = re.escape(word[:-1] if word.endswith("e") else word)
                escaped = rf"(?:{escaped}(?:s|d)?|{stem}(?:ed|ing))"
            pat = re.compile(rf"\b{escaped}\b", re.IGNORECASE)
            if pat.search(normalized_quotes):
                hits.append(ban_clean)
        elif ban_clean.lower() in normalized_quotes:
            hits.append(ban_clean)

    # Always enforce the rhetorical cliché check even if omitted from custom bans.
    if CLICHE_RE.search(text) and not any("not just" in h.lower() for h in hits):
        hits.append("not just X, it's Y")

    return hits


def split_sentences(text: str) -> list[str]:
    """Split prose into sentences while ignoring decimals and common abbreviations."""
    protected = text
    for abbr_re in ABBREVIATION_RES:
        protected = abbr_re.sub(
            lambda m: m.group(0).replace(".", "<DOT>"),
            protected,
        )
    protected = re.sub(r"(?<=\d)\.(?=\d)", "<DOT>", protected)

    raw_parts = re.split(r"(?<=[.!?])\s+|\n{2,}", protected.strip())
    sentences: list[str] = []
    for part in raw_parts:
        restored = part.replace("<DOT>", ".").strip()
        words = re.findall(r"[A-Za-z0-9'’-]+", restored)
        if words:
            sentences.append(restored)
    return sentences


def check_sentence_variance(text: str) -> dict[str, Any]:
    """Compute sentence length statistics and flag low burstiness."""
    sentences = split_sentences(text)
    lengths = [len(re.findall(r"[A-Za-z0-9'’-]+", s)) for s in sentences]
    count = len(lengths)
    if count == 0:
        return {"count": 0, "mean": 0.0, "stdev": 0.0, "min": 0, "max": 0, "low_burstiness": False}

    mean_len = round(statistics.mean(lengths), 2)
    stdev_len = round(statistics.stdev(lengths), 2) if count >= 2 else 0.0
    low_burstiness = count >= 4 and stdev_len < 3.5
    return {
        "count": count,
        "mean": mean_len,
        "stdev": stdev_len,
        "min": min(lengths),
        "max": max(lengths),
        "lengths": lengths,
        "low_burstiness": low_burstiness,
    }


def check_em_dashes(text: str) -> dict[str, Any]:
    """Count em-dashes and spaced double-hyphens against word-count threshold."""
    word_count = len(re.findall(r"[A-Za-z0-9'’-]+", text))
    em_count = text.count("—") + len(re.findall(r"(?<!-)\s--\s(?!-)", text))
    threshold = max(2, word_count // 120)
    return {
        "count": em_count,
        "threshold": threshold,
        "word_count": word_count,
        "overuse": em_count > threshold,
    }


def check_spelling_bleed(text: str, region: str) -> list[dict[str, str]]:
    """Detect unambiguous US vs UK spelling mismatches outside inline code and direct quotes."""
    prose = INLINE_CODE_RE.sub(" ", text)
    prose = DOUBLE_QUOTED_RE.sub(" ", prose)
    tokens = re.findall(r"\b[A-Za-z]+\b", prose)
    us_to_uk = dict(US_TO_UK_BASES + EXTRA_US_TO_UK)
    uk_to_us = {uk: us for us, uk in us_to_uk.items() if uk != "analyses"}

    mismatches: list[dict[str, str]] = []
    seen: set[str] = set()

    for tok in tokens:
        low = tok.lower()
        if region in ("UK", "PK-UK-Hybrid"):
            if low in us_to_uk and low not in seen:
                seen.add(low)
                mismatches.append({"found": tok, "expected": us_to_uk[low], "rule": f"UK spelling ({region})"})
        elif region == "US":
            if low in uk_to_us and low not in seen:
                seen.add(low)
                mismatches.append({"found": tok, "expected": uk_to_us[low], "rule": "US spelling (US)"})

    return mismatches


def check_academic_contractions(text: str, register: str) -> list[str]:
    """Flag contractions when the active register is Academic."""
    if register != "Academic":
        return []
    normalized = text.replace("’", "'")
    found: list[str] = []
    for match in ACADEMIC_CONTRACTION_RE.finditer(normalized):
        val = match.group(0)
        if val not in found:
            found.append(val)
    return found


def check_ocr_tags(text: str) -> list[str]:
    """Detect unresolved OCR uncertainty tags outside inline code examples."""
    prose = INLINE_CODE_RE.sub(" ", text)
    matches = re.findall(r"\[(?:ILLEGIBLE|VERIFY|INFERRED)(?::[^\[\]\n]{0,200})?\]", prose)
    return matches


def check_invisible_marks(text: str) -> list[str]:
    """Detect zero-width and soft-hyphen characters."""
    found: list[str] = []
    for ch, label in INVISIBLE_MARKS.items():
        hits = [m.start() for m in re.finditer(ch, text)]
        if ch in ("\u200c", "\u200d"):
            # Joiners are legitimate inside emoji and scripts such as Urdu.
            hits = [i for i in hits if all(c.isascii() for c in text[max(i - 1, 0):i + 2:2])]
        if hits:
            found.append(f"{label} x{len(hits)}")
    return found


def run_audit(
    text: str,
    profile_path: Path,
    register_override: str | None = None,
    region_override: str | None = None,
) -> dict[str, Any]:
    """Execute all deterministic draft checks and return structured report."""
    profile = parse_voice_profile(profile_path)
    register = register_override or str(profile.get("active_register", "Editorial"))
    sub_cfg = profile.get("sub_profiles", {}).get(register, {})
    region = region_override or str(
        sub_cfg.get("region_override") or profile.get("default_region", "PK-UK-Hybrid")
    )

    prose_only = FENCED_CODE_RE.sub("\n", text)
    hard_bans_hits = check_hard_bans(prose_only, profile.get("hard_bans", []))
    variance = check_sentence_variance(prose_only)
    em_dashes = check_em_dashes(prose_only)
    spelling_bleed = check_spelling_bleed(prose_only, region)
    contractions = check_academic_contractions(prose_only, register)
    ocr_tags = check_ocr_tags(prose_only)
    invisible_marks = check_invisible_marks(text)

    issues: list[dict[str, Any]] = []
    if hard_bans_hits:
        issues.append({"code": "HARD_BANS", "details": hard_bans_hits})
    if variance["low_burstiness"]:
        issues.append({
            "code": "LOW_BURSTINESS",
            "details": f"stdev={variance['stdev']} (< 3.5 across {variance['count']} sentences)",
        })
    if em_dashes["overuse"]:
        issues.append({
            "code": "EM_DASH_OVERUSE",
            "details": f"count={em_dashes['count']} > threshold={em_dashes['threshold']}",
        })
    if spelling_bleed:
        issues.append({"code": "SPELLING_BLEED", "details": spelling_bleed})
    if contractions:
        issues.append({"code": "ACADEMIC_CONTRACTIONS", "details": contractions})
    if ocr_tags:
        issues.append({"code": "UNRESOLVED_OCR_TAGS", "details": ocr_tags})
    if invisible_marks:
        issues.append({"code": "INVISIBLE_AI_MARKS", "details": invisible_marks})

    return {
        "status": "FAIL" if issues else "PASS",
        "register": register,
        "region": region,
        "metrics": {
            "word_count": em_dashes["word_count"],
            "sentences": variance["count"],
            "mean_sentence_words": variance["mean"],
            "sentence_stdev": variance["stdev"],
            "min_sentence_words": variance["min"],
            "max_sentence_words": variance["max"],
            "em_dashes": em_dashes["count"],
        },
        "issues": issues,
    }


def _format_human_report(report: dict[str, Any]) -> str:
    """Format audit result for CLI display."""
    m = report["metrics"]
    lines = [
        f"STATUS: {report['status']} | Register: {report['register']} | Region: {report['region']}",
        (
            f"METRICS: words={m['word_count']}, sentences={m['sentences']}, "
            f"mean={m['mean_sentence_words']}w, stdev={m['sentence_stdev']}w, "
            f"range={m['min_sentence_words']}-{m['max_sentence_words']}w, em_dashes={m['em_dashes']}"
        ),
    ]
    if report["issues"]:
        lines.append("ISSUES:")
        for issue in report["issues"]:
            lines.append(f"  - {issue['code']}: {issue['details']}")
    else:
        lines.append("ISSUES: none")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    skill_root = Path(__file__).resolve().parent.parent
    md_profile = skill_root / "references" / "voice-profile.md"
    yaml_profile = skill_root / "profiles" / "voice_profile.yaml"
    default_profile = md_profile if md_profile.is_file() or not yaml_profile.is_file() else yaml_profile
    plugin_data = os.environ.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        for name in ("voice-profile.md", "voice_profile.yaml"):
            if (Path(plugin_data) / name).is_file():
                default_profile = Path(plugin_data) / name
                break
    parser = argparse.ArgumentParser(description="Audit draft text against Texter voice rules.")
    parser.add_argument("--profile", type=Path, default=default_profile, help="Path to voice-profile.md or voice_profile.yaml")
    parser.add_argument("--register", choices=VALID_REGISTERS, help="Active register override")
    parser.add_argument("--region", choices=VALID_REGIONS, help="Active region override")
    parser.add_argument("--file", type=Path, help="Read draft text from file")
    parser.add_argument("--text", type=str, help="Inline draft text to audit")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    try:
        if not args.profile.is_file():
            raise ValueError(f"Profile not found: {args.profile}")
        if args.text is not None:
            if len(args.text.encode("utf-8")) > MAX_TEXT_BYTES:
                raise ValueError(f"--text exceeds max allowed size ({MAX_TEXT_BYTES} bytes).")
            draft_text = args.text
        elif args.file is not None:
            draft_text = _read_bounded_text(args.file, MAX_TEXT_BYTES, "Draft file")
        elif not sys.stdin.isatty():
            draft_text = sys.stdin.read(MAX_TEXT_BYTES + 1)
            if len(draft_text.encode("utf-8")) > MAX_TEXT_BYTES:
                raise ValueError(f"stdin exceeds max allowed size ({MAX_TEXT_BYTES} bytes).")
        else:
            parser.error("Provide --text, --file, or pipe draft text on stdin.")
            return 2

        report = run_audit(
            text=draft_text,
            profile_path=args.profile,
            register_override=args.register,
            region_override=args.region,
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(_format_human_report(report))

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
