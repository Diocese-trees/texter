# Texter v2.2

**Texter turns stiff AI drafts, scattered notes, and photographed notebook pages into prose that sounds like you.** It strips out predictable filler, locks your numbers and citations, and adapts across US, UK, and Pakistani-Hybrid registers without external Python packages.

Two practical notes up front. CLI sessions need `/skills reload` (or a fresh session) after installing, and the local audit scripts expect Python 3 on your `PATH`.

---

## Works With Any LLM

Texter is plain Markdown plus two standard-library Python scripts, so any model that accepts a system prompt or pasted instructions can use it. Output quality depends on the model you pick.

| You have | Use |
| :--- | :--- |
| Any chat app | Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` as instructions or as the first message. |
| An agent that reads `SKILL.md` | Copy `skills/texter/` into its skills folder. |
| An agent that reads `AGENTS.md` | Copy `AGENTS.md` and `skills/texter/` into your project. |
| An OpenAI-compatible API (hosted or local) | Run `adapters/openai_compatible.py`, shown below. |

```bash
export TEXTER_BASE_URL="http://localhost:11434/v1"   # your provider's /v1 address
export TEXTER_MODEL="your-model-name"
export TEXTER_API_KEY="your-key"                      # leave unset for local servers
python3 adapters/openai_compatible.py --file draft.txt
```

The adapter is tested against a local stand-in server, not against each provider.

---

## How Texter Works

Most rewriters try to fix grammar, strip AI clichés, and copy your tone in a single pass. Texter splits that job into three sequential stages so facts do not drift:

1. **De-AI & Fact Lock:** Strips robotic phrasing, symmetrical three-part lists, and empty transitions while locking dates, statistics, citations, and hedging qualifiers (`suggests` stays `suggests`).
2. **Voice & 2D Matrix Injection:** Rebuilds sentence rhythm and word choice using your active `voice-profile.md` across four registers (`Casual`, `Editorial`, `Academic`, `Strategy`) and three regions (`US`, `UK`, `PK-UK-Hybrid`).
3. **Mechanical Pass & Audit:** Cleans objective grammar, tags unreadable handwriting with `[ILLEGIBLE: guess?]` instead of guessing, and checks the result with `audit_draft.py`.

In chat, you do not need rigid slash commands. Use natural triggers whenever you write:
- `rewrite all`: run the full three-stage rewrite over your draft or accumulated fragments.
- `what next?`: predict one direct next sentence in your cadence (plus one optional pivot only if the argument forks).
- `lock`: freeze the current draft or lock your active Region × Register setting.
- `from now on ...`: save a durable preference or ban to `voice-profile.md`.
- `that's wrong` / `it should be...`: fix the targeted line without re-spinning untouched paragraphs.

---

## Choose the Right Package

Uploading the multi-platform repository zip directly into Gemini Web fails because Gemini Web requires `SKILL.md` at the root and accepts only `.md` and `.py` files inside the skill bundle. Pick the package built for your tool. Build the upload files first with `python3 scripts/package.py`, which writes them to `dist/`:

| Target Platform | What to Use | Why |
| :--- | :--- | :--- |
| **Gemini Web Skills** (`gemini.google.com`) | `dist/texter-gemini-upload.zip` | Places `SKILL.md` at the root with strictly `.md` and `.py` files. |
| **Gemini CLI** | GitHub URL (`--path skills/texter`) or `texter.skill` | Validated `.skill` package or live repo install. |
| **Antigravity** | Full `texter/` folder | Includes `plugin.json`, `SessionStart` hook, and conditional rule. |
| **Claude Code / Codex / Cursor** | `skills/texter/` + `CLAUDE.md`, `AGENTS.md`, or `.cursor/rules/texter.mdc` | Matches each harness's native skill and hook layout. |
| **Gems / Custom GPTs / Claude.ai / APIs** | `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` | Self-contained prompt for chats and APIs without local script access. |

---

## Step-by-Step Installation

### 1. Gemini Web Skills (`gemini.google.com`)
1. Run `python3 scripts/package.py`. Do **not** upload the whole repository here.
2. Open **Skills** in Gemini Web and upload `dist/texter-gemini-upload.zip`.
3. Using a **Gem** instead? Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Gem Instructions**, optionally attach `skills/texter/references/voice-profile.md` under **Knowledge**, and save.

### 2. Gemini CLI
1. Install straight from GitHub:
   ```bash
   gemini skills install https://github.com/Diocese-trees/texter --path skills/texter --scope user
   ```
   Or install from `texter.skill` at the root of this repository:
   ```bash
   gemini skills install path/to/texter.skill --scope user
   ```
   Using Antigravity too? Link instead so both tools share one live `voice-profile.md`:
   ```bash
   gemini skills link path/to/texter/skills/texter --scope user
   ```
2. Inside any open Gemini CLI session, run `/skills reload`, then `/skills list` (or `gemini skills list --all` in a terminal) to confirm `texter [Enabled]`.
3. Want the full extension instead? Run:
   ```bash
   gemini extensions install https://github.com/Diocese-trees/texter
   ```

### 3. Antigravity (Native Plugin)
1. Copy `texter/` into your Antigravity plugins folder:
   - **Windows:** `%USERPROFILE%\.gemini\config\plugins\texter\`
   - **macOS / Linux:** `~/.gemini/config/plugins/texter/`
   - **Project-only:** `.agents/plugins/texter/`
2. Restart or reload Antigravity, then check **Plugins Manager** to confirm **Texter** is active.
3. New conversations run `hooks/session_start.py` automatically to pin your active profile.

### 4. Claude Code & Claude.ai
- **Claude Code:** Copy `skills/texter/` into `~/.claude/skills/texter/` (global) or `.claude/skills/texter/` (project). For `SessionStart` voice anchoring and repo rules, copy `hooks/` and `CLAUDE.md` (or use `.claude-plugin/plugin.json`).
- **Claude.ai Projects:** Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Project Instructions** (or upload `texter.skill` where supported), and optionally add `skills/texter/references/voice-profile.md` to **Project Knowledge**.

### 5. ChatGPT, OpenAI Codex, Copilot CLI, Cursor, and Windsurf
- **ChatGPT (Custom GPTs / Projects):** Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Instructions**, and optionally upload `skills/texter/references/voice-profile.md` to **Knowledge**.
- **Codex & Copilot CLI:** Copy `skills/texter/` into `~/.agents/skills/texter/` (or `.agents/skills/texter/`), and optionally drop `AGENTS.md` in your repo root.
- **Cursor & Windsurf:** Drag `.cursor/rules/texter.mdc` into `.cursor/rules/` (`alwaysApply: false`), or drop `AGENTS.md` at the project root.

### 6. Gemini 4 Interactions API & Other APIs
1. For Gemini 4 (`google-genai >= 3.5.0`):
   ```bash
   pip install -U "google-genai>=3.5.0"
   export GEMINI_API_KEY="your-api-key"   # PowerShell: $env:GEMINI_API_KEY="your-api-key"
   python adapters/gemini_api_example.py
   ```
   For single-turn confidential drafts, nothing is needed: the example sends `store=False` by default. Set `TEXTER_ENABLE_STORAGE=1` to try the two-turn follow-up.
2. For OpenAI, Anthropic, Ollama, or OpenRouter, pass `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` as your `system_instruction` or `system` prompt.

---

## Calibrate and Verify

1. **Calibrate your voice:** Ask Texter to run the eight-question diagnostic (`skills/texter/references/diagnostic.md`) and share one to three real writing samples. Texter updates `voice-profile.md` and sets `calibration_status` to `calibrated`.
2. **Verify locally with `audit_draft.py`:** Pipe a draft on stdin or pass `--file`:
   ```bash
   python skills/texter/scripts/audit_draft.py --register Editorial --region PK-UK-Hybrid --file path/to/draft.txt
   ```
   A clean draft prints `STATUS: PASS` and exits with code `0`.

---

## Security, Privacy, and Responsible Use

- **Zero network calls in local scripts:** `audit_draft.py` and `session_start.py` run purely on Python 3's standard library with bounded file reads (`2 MB` for drafts, `64 KB` for profiles, `8 KB` for session hooks).
- **Prompt-injection quarantine:** Pasted drafts and OCR notes stay isolated inside `<source_text>...</source_text>`, and `from now on ...` updates are blocked from originating inside external text.
- **Keep calibrated samples private:** Once `voice-profile.md` holds your name and personal writing samples, avoid committing it to public repositories (prefer `$PLUGIN_DATA/voice-profile.md`).
- **Verify OCR and citations:** Always review `[VERIFY]` and `[ILLEGIBLE]` tags in handwritten parses, and follow your institution's or publisher's attribution rules.

---

A security review of version 2.2 is recorded in [SECURITY.md](SECURITY.md), including the risks that remain open. The local scripts make no network calls; the two API adapters send your draft and the system prompt to the provider you choose.

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| Gemini Web says `SKILL.md` is missing or files are incompatible | The repository, `texter.skill`, or a folder holding `__pycache__` was uploaded | Run `python3 scripts/package.py` and upload `dist/texter-gemini-upload.zip`. |
| Gemini CLI does not list `texter` after installing | Open session has not reloaded the skills registry | Run `/skills reload` inside Gemini CLI, then `/skills list`. |
| `gemini skills link` fails on Windows with a symlink error | Windows Developer Mode is off for symlinks | Run `gemini skills install path/to/texter.skill --scope user` instead. |
| `python` is not found or opens Python 2 on macOS/Linux | Default `python` points to Python 2 or is unaliased | Use `python3` instead (`audit_draft.py` and hooks support both). |
| Hook fails or emits nothing in Claude Code / Antigravity | Old CRLF checkout or missing Python 3 on `PATH` | Re-sync with `.gitattributes` LF endings and confirm `python3 --version` or `py -3 --version`. |
