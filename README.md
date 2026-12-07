# Texter v2.0

**Texter turns generic AI drafts, rough notes, and handwritten OCR scans into writing that sounds like you.** It strips out predictable phrasing, locks numbers and citations, and adapts cleanly across US, UK, and Pakistani-Hybrid registers without external Python dependencies.

Two quick caveats before you start. CLI sessions need `/skills reload` (or a restart) after installation, and uploading the full multi-platform repository zip directly into Gemini Web fails because Gemini Web requires `SKILL.md` at the root with only `.md` and `.py` files.

---

## Which Package Do You Need?

- **Gemini Web Skills upload (`gemini.google.com`):** Use `texter-gemini-upload.zip`, `texter-gemini-folder.zip`, or upload the `skills/texter/` folder directly. It places `SKILL.md` at the root and contains only `.md` and `.py` files. Do **not** upload the full multi-platform plugin zip (`texter-v2.0.zip`) into Gemini Web Skills.
- **Gemini CLI / Antigravity / Claude Code / Codex:** Use the full repository (`texter/`) or `texter.skill`.

## What Is Inside

```text
texter/
├── texter.skill                           # Validated skill archive for Gemini CLI & skill uploaders
├── plugin.json                            # Antigravity native plugin manifest
├── gemini-extension.json                  # Gemini CLI extension manifest
├── .claude-plugin/plugin.json             # Claude Code plugin manifest
├── hooks.json                             # Antigravity SessionStart hook config
├── hooks/
│   ├── hooks.json                         # Claude Code SessionStart hook config
│   ├── run-hook.cmd                       # Cross-OS Windows/Unix launcher
│   └── session_start.py                   # Multi-runtime voice anchor hook
├── AGENTS.md / CLAUDE.md / GEMINI.md      # Drop-in root instruction files
├── rules/texter-voice.md                  # Antigravity conditional rule (model_decision)
├── .cursor/rules/texter.mdc               # Cursor drop-in rule (alwaysApply: false)
├── adapters/
│   ├── SYSTEM_PROMPT_SINGLE_FILE.md       # Self-contained prompt for Gems, Custom GPTs & APIs
│   └── gemini_api_example.py              # Gemini 4 Interactions API + audit example
├── LICENSE                                # MIT License
└── skills/texter/                         # Clean .md + .py bundle (safe for Gemini Web upload)
    ├── SKILL.md
    ├── references/
    │   ├── diagnostic.md
    │   ├── ocr-parser.md
    │   ├── region-register-matrix.md
    │   └── voice-profile.md
    └── scripts/audit_draft.py
```

---

## Step-by-Step Installation

Pick your tool below. You only need the piece built for your environment.

### 1. Gemini Web Skills (`gemini.google.com`)
1. Download `texter-gemini-upload.zip` (or upload the `skills/texter/` folder directly).
2. In Gemini Web, open **Skills** and upload the zip or folder. Because `SKILL.md` sits at the root and every bundled file is `.md` or `.py`, metadata validation passes cleanly.
3. Prefer a Gem instead? Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Gem Instructions**, optionally attach `skills/texter/references/voice-profile.md` under **Knowledge**, and click **Save**.

### 2. Gemini CLI (Direct GitHub or `.skill` File)
1. Install straight from GitHub:
   ```bash
   gemini skills install https://github.com/Diocese-trees/texter --path skills/texter --scope user
   ```
   Or install from `texter.skill` at the root of this repository:
   ```bash
   gemini skills install path/to/texter.skill --scope user
   ```
   Want Antigravity and Gemini CLI to share one live `voice-profile.md`? Link instead:
   ```bash
   gemini skills link path/to/texter/skills/texter --scope user
   ```
2. Run `/skills reload` inside any open Gemini CLI session, then run `/skills list` (or `gemini skills list --all` in a terminal) to confirm `texter [Enabled]`.
3. To install the full extension instead of only the skill, run:
   ```bash
   gemini extensions install https://github.com/Diocese-trees/texter
   ```

### 3. Antigravity (Native Plugin)
1. Copy the `texter/` folder into your Antigravity plugins directory:
   - **Windows:** `%USERPROFILE%\.gemini\config\plugins\texter\`
   - **macOS / Linux:** `~/.gemini/config/plugins/texter/`
   - **Project-only:** `.agents/plugins/texter/`
2. Restart or reload Antigravity.
3. Open **Plugins Manager** and verify **Texter** is active. New sessions run `hooks/session_start.py` automatically to pin your voice profile.

### 4. Claude Code & Claude.ai
- **Claude Code:** Copy `skills/texter/` into `~/.claude/skills/texter/` (global) or `.claude/skills/texter/` (project). For `SessionStart` voice anchoring and repo rules, also copy `hooks/` and `CLAUDE.md` (or use `.claude-plugin/plugin.json`).
- **Claude.ai Projects:** Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Project Instructions** (or upload `texter.skill` where skill upload is supported), and optionally add `skills/texter/references/voice-profile.md` to **Project Knowledge**.

### 5. ChatGPT, OpenAI Codex, Copilot CLI, Cursor, and Windsurf
- **ChatGPT (Custom GPTs / Projects):** Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Instructions**, and optionally upload `skills/texter/references/voice-profile.md` to **Knowledge**.
- **Codex & Copilot CLI:** Copy `skills/texter/` into `~/.agents/skills/texter/` (or `.agents/skills/texter/`), and optionally drop `AGENTS.md` into your repository root.
- **Cursor & Windsurf:** Drag `.cursor/rules/texter.mdc` into `.cursor/rules/` (`alwaysApply: false`), or drop `AGENTS.md` at the project root.

### 6. Gemini 4 Interactions API & Other APIs
1. For Gemini 4 (`google-genai >= 3.5.0`), install the SDK and run the example:
   ```bash
   pip install -U "google-genai>=3.5.0"
   export GEMINI_API_KEY="your-api-key"   # PowerShell: $env:GEMINI_API_KEY="your-api-key"
   python adapters/gemini_api_example.py
   ```
2. For OpenAI, Anthropic, Ollama, or OpenRouter, pass `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` as your `system_instruction` or `system` prompt.

---

## Calibrate and Verify

1. **Calibrate your voice:** Ask Texter to run the 8-question diagnostic (`skills/texter/references/diagnostic.md`) and paste 1 to 3 samples of your own writing. Texter fills `voice-profile.md` and flips `calibration_status` to `calibrated`.
2. **Use natural triggers in chat:**
   - `rewrite all`: run the full 3-stage pipeline on your draft or accumulated fragments.
   - `what next?`: generate one direct continuation (plus an optional pivot when warranted) without repeating prior lines.
   - `lock`: freeze the current draft or active Region × Register setting.
   - `from now on ...`: save a new preference or ban into `voice-profile.md`.
   - `that's wrong` / `it should be...`: fix a targeted span without re-spinning untouched paragraphs.
3. **Run the deterministic draft auditor:**
   ```bash
   python skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --text "Short point first. When teams organise work around real buyer problems, behaviour changes fast. Clear beats loud. Every extra buzzword weakens trust before anyone finishes reading the opening line."
   ```
   Expected result: `STATUS: PASS` (exit `0`).

---

## Troubleshooting

- **Gemini Web says `SKILL.md` is missing or files are incompatible:** You uploaded the full repository/plugin zip instead of the skill-only package. Upload `texter-gemini-upload.zip`, `texter-gemini-folder.zip`, or the `skills/texter/` folder directly.
- **Skill missing after install in Gemini CLI:** Run `/skills reload` inside your active session, then `/skills list`.
- **Windows symlink error on `gemini skills link`:** Use `gemini skills install path/to/texter.skill --scope user` instead. It copies the validated archive directly without needing Developer Mode symlinks.
- **`python` missing or points to Python 2 on macOS/Linux:** Run `python3` instead of `python`.
- **No third-party Python dependencies:** `audit_draft.py` and `session_start.py` use Python 3's standard library only. Only `adapters/gemini_api_example.py` requires `google-genai`.
