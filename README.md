# Texter v2.0

**Texter turns generic AI drafts, rough notes, and handwritten OCR scans into writing that sounds like you.** It strips out predictable phrasing, locks numbers and citations, and adapts cleanly across US, UK, and Pakistani-Hybrid registers without external Python dependencies.

Two quick caveats before you start. CLI sessions need `/skills reload` (or a restart) after installation, and the local audit scripts require Python 3 on your `PATH`.

---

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
│   ├── SYSTEM_PROMPT_SINGLE_FILE.md       # Self-contained prompt for Web LLMs & APIs
│   └── gemini_api_example.py              # Gemini 4 Interactions API + audit example
├── LICENSE                                # MIT License
└── skills/texter/                         # Agent Skills Open Standard bundle
    ├── SKILL.md
    ├── profiles/voice_profile.yaml
    ├── references/
    │   ├── diagnostic.md
    │   ├── ocr-parser.md
    │   └── region-register-matrix.md
    └── scripts/audit_draft.py
```

---

## Step-by-Step Installation

Pick your tool below. You only need the piece built for your environment.

### 1. Gemini CLI (Recommended: Direct GitHub or `.skill` File)
1. Install straight from GitHub:
   ```bash
   gemini skills install https://github.com/Diocese-trees/texter --path skills/texter --scope user
   ```
   Or install from the downloaded `texter.skill` file at the root of this repository/archive:
   ```bash
   gemini skills install path/to/texter.skill --scope user
   ```
   Want Antigravity and Gemini CLI to share one live `voice_profile.yaml`? Link instead:
   ```bash
   gemini skills link path/to/texter/skills/texter --scope user
   ```
2. Run `/skills reload` inside any open Gemini CLI session, then run `/skills list` (or `gemini skills list --all` in a terminal) to confirm `texter [Enabled]`.
3. To install the full extension instead of only the skill, run:
   ```bash
   gemini extensions install https://github.com/Diocese-trees/texter
   ```

### 2. Antigravity (Native Plugin)
1. Copy the `texter/` folder into your Antigravity plugins directory:
   - **Windows:** `%USERPROFILE%\.gemini\config\plugins\texter\`
   - **macOS / Linux:** `~/.gemini/config/plugins/texter/`
   - **Project-only:** `.agents/plugins/texter/`
2. Restart or reload Antigravity.
3. Open **Plugins Manager** and verify **Texter** is active. New sessions run `hooks/session_start.py` automatically to pin your voice profile.

### 3. Claude Code
1. Copy `skills/texter/` into `~/.claude/skills/texter/` (global) or `.claude/skills/texter/` (project).
2. For full `SessionStart` voice anchoring and repo rules, also copy `hooks/` and `CLAUDE.md` (or use `.claude-plugin/plugin.json`).

### 4. Web LLMs (Gemini Gems, ChatGPT Custom GPTs, Claude.ai Projects)
Web chats cannot read local scripts. Use the single-file prompt instead:
1. Open `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` and paste or upload it into **Instructions** (Gem Instructions, Custom GPT Instructions, or Claude Project Instructions).
2. Optionally upload `skills/texter/profiles/voice_profile.yaml` into **Knowledge** so your calibrated rules stay handy.
3. Save and start drafting.

### 5. OpenAI Codex, Copilot CLI, Cursor, and Windsurf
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

1. **Calibrate your voice:** Ask Texter to run the 8-question diagnostic (`skills/texter/references/diagnostic.md`) and paste 1 to 3 samples of your own writing. Texter fills `voice_profile.yaml` and flips `calibration_status` to `calibrated`.
2. **Use natural triggers in chat:**
   - `rewrite all`: run the full 3-stage pipeline on your draft or accumulated fragments.
   - `what next?`: generate one direct continuation (plus an optional pivot when warranted) without repeating prior lines.
   - `lock`: freeze the current draft or active Region × Register setting.
   - `from now on ...`: save a new preference or ban into `voice_profile.yaml`.
   - `that's wrong` / `it should be...`: fix a targeted span without re-spinning untouched paragraphs.
3. **Run the deterministic draft auditor:**
   ```bash
   python skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --text "Short point first. When teams organise work around real buyer problems, behaviour changes fast. Clear beats loud. Every extra buzzword weakens trust before anyone finishes reading the opening line."
   ```
   Expected result: `STATUS: PASS` (exit `0`).

---

## Troubleshooting

- **Skill missing after install in Gemini CLI:** Run `/skills reload` inside your active session, then `/skills list`.
- **Windows symlink error on `gemini skills link`:** Use `gemini skills install path/to/texter.skill --scope user` instead. It copies the validated archive directly without needing Developer Mode symlinks.
- **`python` missing or points to Python 2 on macOS/Linux:** Run `python3` instead of `python`.
- **No third-party Python dependencies:** `audit_draft.py` and `session_start.py` use Python 3's standard library only. Only `adapters/gemini_api_example.py` requires `google-genai`.
