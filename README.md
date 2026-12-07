# Texter v2.0 — Universal Personal Voice Humanizer & Writing Co-Pilot

Universal AI writing skill and plugin for **any LLM or coding agent**—transforming AI drafts, rough notes, handwritten OCR scans, articles, and academic/strategy drafts into your authentic voice with zero third-party runtime dependencies.

## Package Layout

```text
texter/
├── plugin.json                            # Antigravity native plugin manifest
├── gemini-extension.json                  # Gemini CLI extension manifest
├── .claude-plugin/plugin.json             # Claude Code plugin manifest
├── hooks.json                             # Multi-runtime SessionStart hook config
├── hooks/session_start.py                 # Python stdlib hook (Antigravity, Claude, Cursor, Copilot)
├── AGENTS.md / CLAUDE.md / GEMINI.md      # Drop-in root instruction files
├── rules/texter-voice.md                  # Antigravity conditional rule (model_decision)
├── .cursor/rules/texter.mdc               # Cursor drop-in rule (alwaysApply: false)
├── assets/logo.svg                        # Plugin icon
├── adapters/
│   ├── SYSTEM_PROMPT_SINGLE_FILE.md       # Self-contained prompt for Web LLMs & any API
│   └── gemini_api_example.py              # Gemini 4 Interactions API + audit_draft.py example
└── skills/texter/                         # Agent Skills Open Standard bundle (also packaged as texter.skill)
    ├── SKILL.md
    ├── profiles/voice_profile.yaml
    ├── references/
    │   ├── diagnostic.md
    │   ├── ocr-parser.md
    │   └── region-register-matrix.md
    └── scripts/audit_draft.py             # Python 3 stdlib deterministic draft auditor
```

---

## Direct Drag-and-Drop Installation (Any LLM)

| Platform / Agent | Direct Drag-and-Drop / Install Method | Notes |
| :--- | :--- | :--- |
| **Antigravity** | Drag/copy `texter/` into `~/.gemini/config/plugins/texter/` (global) or `.agents/plugins/texter/` (project) | Auto-loads manifest, `SessionStart` hook, `rules/texter-voice.md`, and skill; restart/reload to activate. |
| **Gemini CLI** | `gemini skills install texter.skill --scope user` *(or `gemini skills link <path>/skills/texter --scope user`)* | Run `/skills reload` then `/skills list` in Gemini CLI; or install as extension via `gemini extensions install <path>`. |
| **Gemini Web (Gems)** | Drag/upload `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into Gem **Instructions** | Optionally attach `skills/texter/profiles/voice_profile.yaml` in Knowledge. |
| **Claude Code** | Drag/copy `skills/texter/` into `~/.claude/skills/texter/` *(or `.claude/skills/texter/`)* | Also ships `.claude-plugin/plugin.json` and `CLAUDE.md` for repo-level drop-in. |
| **Claude.ai (Projects / Skills)** | Drag `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Project Instructions** *(or upload `texter.skill`)* | Optionally attach `voice_profile.yaml` and `references/*.md` to Project Knowledge. |
| **OpenAI Codex / GitHub Copilot CLI** | Drag/copy `skills/texter/` into `~/.agents/skills/texter/` *(or drop `AGENTS.md` in repo root)* | Works natively with the Agent Skills Open Standard. |
| **ChatGPT (Custom GPTs / Projects)** | Paste or drag `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Instructions** | Optionally upload `voice_profile.yaml` to Knowledge. |
| **Cursor / Windsurf** | Drag `.cursor/rules/texter.mdc` into `.cursor/rules/` *(or drop `AGENTS.md` in project root)* | Uses `alwaysApply: false` so it loads only on writing tasks. |
| **Any API / Local LLM** *(Gemini 4, OpenAI, Anthropic, Ollama, OpenRouter)* | Pass `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` as `system_instruction` / `system` prompt | See `adapters/gemini_api_example.py` for the Gemini 4 Interactions API (`google-genai >= 3.5.0`) + deterministic audit pattern. |

---

## Quick Start

1. **Calibrate your voice:** Answer the 8-question diagnostic in `skills/texter/references/diagnostic.md` (with 1–3 writing samples) to populate `skills/texter/profiles/voice_profile.yaml` and set `calibration_status: calibrated`.
2. **Use natural triggers in chat:**
   - `rewrite all` — run the full 3-stage Humanize pipeline on your draft or accumulated buffer
   - `what next?` — get 1 direct continuation (+ optional pivot) without paraphrasing
   - `lock` — freeze the current draft or active Region × Register setting
   - `from now on ...` — persist a new rule or ban (updates `voice_profile.yaml` or emits updated YAML in web LLMs)
   - `that's wrong` / `it should be...` — apply surgical correction to a targeted span
3. **Run the deterministic draft auditor (Python 3 stdlib, zero external packages):**
   ```bash
   python skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --text "Your draft text here."
   # On macOS/Linux if python points to Python 2:
   python3 skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --file draft.txt
   ```


---

## Step-by-Step Installation Guide

### Step 0 — Extract the Archive
Unzip `texter-complete-v2.0.zip` into any working folder. Inside, you will find:
- `texter.skill` — validated `.skill` package for Gemini CLI and skill uploaders
- `texter/` — complete universal plugin, rules, adapters, and skill bundle

---

### 1. Antigravity (Native Plugin — Windows / macOS / Linux)
1. Copy the extracted `texter/` folder into your Antigravity plugins directory:
   - **Global (all projects):**
     - Windows: `%USERPROFILE%\.gemini\config\plugins\texter\`
     - macOS / Linux: `~/.gemini/config/plugins/texter/`
   - **Project-only:** `.agents/plugins/texter/` inside your repository.
2. Restart or reload Antigravity.
3. Open **Plugins Manager** and confirm **Texter** appears as installed and enabled. New conversations will automatically run the `SessionStart` hook (`hooks/session_start.py`) to pin `voice_profile.yaml`.

---

### 2. Gemini CLI (Skill or Extension)
1. **Option A — Install as a Skill (recommended):**
   ```bash
   gemini skills install path/to/texter.skill --scope user
   ```
   *(Or, if you also use Antigravity and want both tools to share the exact same live `voice_profile.yaml`, link instead:)*
   ```bash
   gemini skills link path/to/texter/skills/texter --scope user
   ```
2. **Reload and verify:**
   - Inside any open Gemini CLI session, run `/skills reload` followed by `/skills list`.
   - Or in your terminal, run `gemini skills list --all` and confirm `texter [Enabled]` appears.
3. **Option B — Install as a Gemini CLI Extension:**
   ```bash
   gemini extensions install path/to/texter
   ```

---

### 3. Gemini Web (Gems)
1. Open Gemini in your browser and go to **Gem manager** → **New Gem**.
2. Open `texter/adapters/SYSTEM_PROMPT_SINGLE_FILE.md`, copy all contents (or upload the file), and place it into the Gem **Instructions** box.
3. *(Optional)* Upload `texter/skills/texter/profiles/voice_profile.yaml` under **Knowledge** so you can update and re-upload your calibrated profile anytime.
4. Click **Save**.

---

### 4. Claude Code
1. Copy `texter/skills/texter/` into your Claude Code skills directory:
   - **Global:** `~/.claude/skills/texter/`
   - **Project-only:** `.claude/skills/texter/`
2. *(Optional)* Drop `texter/CLAUDE.md` into your repository root (or install via `.claude-plugin/plugin.json`) so Claude Code loads Texter's quarantine, buffer, and audit rules automatically.

---

### 5. Claude.ai (Projects / Skills)
1. Open **Claude.ai** → **Projects** → create or open a Project.
2. Paste or attach `texter/adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Project Instructions** (or upload `texter.skill` directly where skill upload is supported).
3. *(Optional)* Add `texter/skills/texter/profiles/voice_profile.yaml` and `texter/skills/texter/references/*.md` to **Project Knowledge**.

---

### 6. ChatGPT (Custom GPTs / Projects)
1. Open **ChatGPT** → **Explore GPTs** → **Create** (or open a ChatGPT **Project**).
2. Paste the contents of `texter/adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Instructions**.
3. *(Optional)* Upload `texter/skills/texter/profiles/voice_profile.yaml` into **Knowledge** for persistent custom voice settings.
4. Click **Save** / **Create**.

---

### 7. OpenAI Codex & GitHub Copilot CLI
1. Copy `texter/skills/texter/` into your shared agent skills directory:
   - **Global:** `~/.agents/skills/texter/`
   - **Project-only:** `.agents/skills/texter/`
2. *(Optional)* Drop `texter/AGENTS.md` into your project root so Codex, Copilot CLI, Windsurf, Amp, or Zed discover Texter's workflow immediately.

---

### 8. Cursor & Windsurf
1. Drag `texter/.cursor/rules/texter.mdc` into your project's `.cursor/rules/` folder (uses `alwaysApply: false` so it activates only on writing/editing tasks).
2. *(Optional)* Copy `texter/skills/texter/` into `.agents/skills/texter/` and/or drop `texter/AGENTS.md` into the project root for full reference and script access.

---

### 9. Gemini 4 Interactions API / Any LLM API
1. **Gemini 4 Interactions API (`google-genai >= 3.5.0`):**
   ```bash
   pip install -U "google-genai>=3.5.0"
   export GEMINI_API_KEY="your-api-key"   # PowerShell: $env:GEMINI_API_KEY="your-api-key"
   python texter/adapters/gemini_api_example.py
   ```
2. **Any Other API or Local LLM (OpenAI, Anthropic, Ollama, OpenRouter):**
   - Pass the entire contents of `texter/adapters/SYSTEM_PROMPT_SINGLE_FILE.md` as your `system_instruction` / `system` prompt.

---

### Final Step — Calibrate & Verify
1. **Run Voice Calibration:** Start a chat and ask Texter to run the 8-question diagnostic (`texter/skills/texter/references/diagnostic.md`), then paste 1–3 samples of your real writing. Texter will populate `voice_profile.yaml` and set `calibration_status: calibrated`.
2. **Verify the Deterministic Auditor:**
   ```bash
   python texter/skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --text "Short point first. When teams organise work around real buyer problems, behaviour changes fast. Clear beats loud. Every extra buzzword weakens trust before anyone finishes reading the opening line."
   ```
   Expected output: `STATUS: PASS` (exit code `0`).

---

### Troubleshooting
- **Gemini CLI says skill not found after install:** Run `/skills reload` inside your active Gemini CLI session, then `/skills list` (or check `gemini skills list --all` in a new terminal).
- **Windows symlink permission error on `gemini skills link`:** Use `gemini skills install path/to/texter.skill --scope user` instead—it copies the validated skill cleanly without requiring Developer Mode symlinks.
- **`python` not found or points to Python 2 on macOS/Linux:** Run `python3` instead of `python` for `audit_draft.py` and `session_start.py`.
- **No external Python packages needed:** Both `audit_draft.py` and `session_start.py` use Python 3's standard library only (unless you specifically run `adapters/gemini_api_example.py`, which requires `google-genai >= 3.5.0`).
