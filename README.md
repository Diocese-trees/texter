<p align="center"><img src="assets/logo.svg" alt="Texter logo" width="160"></p>

# Texter v2.2

**Texter turns stiff AI drafts, scattered notes, and photographed notebook pages into prose that sounds like you.** It strips out predictable filler, locks your numbers and citations, and adapts across US, UK, and Pakistani-Hybrid registers without external Python packages.

Two practical notes up front. CLI sessions need `/skills reload` (or a fresh session) after installing, and the local audit scripts expect Python 3 on your `PATH`.

---

## Download

| App | Zip | Folder | How |
| :--- | :--- | :--- | :--- |
| **Claude** | [Download](https://github.com/Diocese-trees/texter/raw/main/downloads/claude/texter-claude.zip) | [`downloads/claude/`](downloads/claude) | In Claude, open **Plugins**, then **Add** and **Upload plugin** (or **Customize > Skills > Upload a skill**). Code execution must be on. |
| **Gemini web Skills** | [Download](https://github.com/Diocese-trees/texter/raw/main/downloads/gemini-web/texter-gemini-web.zip) | [`downloads/gemini-web/`](downloads/gemini-web) | Instructions only, no Python. In Gemini, **Switch to Spark > Skills > Upload**. |
| **Antigravity** | [Download](https://github.com/Diocese-trees/texter/raw/main/downloads/antigravity/texter-antigravity.zip) | [`downloads/antigravity/`](downloads/antigravity) | Unzip into your Antigravity plugins folder. |
| **ChatGPT** | [Download](https://github.com/Diocese-trees/texter/raw/main/downloads/chatgpt/texter-chatgpt.zip) | [`downloads/chatgpt/`](downloads/chatgpt) | Open **Plugins > Skills** and upload. No Skills there? Paste `downloads/chatgpt/instructions.md` into a Project. |
| **Others** | [Download](https://github.com/Diocese-trees/texter/raw/main/downloads/others/texter-others.zip) | [`downloads/others/`](downloads/others) | Unzip into the app's skills folder, or paste `downloads/others/instructions.md`. |

**Drag and drop from this page:** [`SKILL.md`](SKILL.md) is the whole of Texter in one file, for apps that accept a single skill file. Do not upload a zip of the entire repository, because apps expect one skill, not a project.

---

## Easy Start (No Coding)

This works in ChatGPT, Claude, Gemini and most other chat apps. If you are not old enough to have an account, ask a grown-up to do it with you.

1. **Click this link:** [Texter instructions](adapters/SYSTEM_PROMPT_SINGLE_FILE.md).
2. **Press the copy button.** It looks like two small squares, near the top right of the page.
3. **Open your chat app** and start a new chat.
4. **Paste.** Hold `Ctrl` and press `V`. On a Mac, hold `Command` and press `V`. On a phone, press and hold the message box, then tap **Paste**.
5. **Press send.**
6. **Type `rewrite all`, then paste your writing under it.** Press send again.

Done! Texter now rewrites your words. If you open a new chat, do these steps again.

> Never paste passwords or secrets into a chat app.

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

## Step-by-Step Installation

### 1. Gemini Web Skills (`gemini.google.com`)

Google limits Skills to people aged 18 or over with a personal account and a Google AI Pro or Ultra plan, with **Keep activity** on. It is not offered in the UK, the European Economic Area, Switzerland or Nigeria ([Google's help page](https://support.google.com/gemini/answer/17094296)). If that rules you out, use **Easy Start** above.

1. **Download this file:** [texter-gemini-web.zip](https://github.com/Diocese-trees/texter/raw/main/downloads/gemini-web/texter-gemini-web.zip). Do not unzip it.
2. **Go to** [gemini.google.com](https://gemini.google.com).
3. On the left, click **Switch to Spark**, then **Skills**.
4. At the top, click **Upload**.
5. Pick the file you downloaded, then click **Open**.
6. At the top, click **Create**.
7. To use it, type `/` and choose **texter**.

### 2. Gemini CLI
1. Install straight from GitHub:
   ```bash
   gemini skills install https://github.com/Diocese-trees/texter --path downloads/gemini-web/texter --scope user
   ```
   Or install from a downloaded copy of the repository:
   ```bash
   gemini skills install path/to/downloads/gemini-web/texter --scope user
   ```
   Using Antigravity too? Link instead so both tools share one live `voice-profile.md`:
   ```bash
   gemini skills link path/to/texter/downloads/gemini-web/texter --scope user
   ```
2. Inside any open Gemini CLI session, run `/skills reload`, then `/skills list` (or `gemini skills list --all` in a terminal) to confirm `texter [Enabled]`.
3. Want the full extension instead? Run:
   ```bash
   gemini extensions install https://github.com/Diocese-trees/texter
   ```

### 3. Antigravity (Native Plugin)

The Antigravity download leaves out the session start hook because of the path risk noted in [SECURITY.md](SECURITY.md). Texter still reads your profile when it runs.

1. Copy `texter/` into your Antigravity plugins folder:
   - **Windows:** `%USERPROFILE%\.gemini\config\plugins\texter\`
   - **macOS / Linux:** `~/.gemini/config/plugins/texter/`
   - **Project-only:** `.agents/plugins/texter/`
2. Restart or reload Antigravity, then check **Plugins Manager** to confirm **Texter** is active.
3. New conversations run `hooks/session_start.py` automatically to pin your active profile.

### 4. Claude Code & Claude.ai
- **Claude Code:** Copy `skills/texter/` into `~/.claude/skills/texter/` (global) or `.claude/skills/texter/` (project). For `SessionStart` voice anchoring and repo rules, copy `hooks/` and `CLAUDE.md` (or use `.claude-plugin/plugin.json`).
- **Claude.ai Projects:** Paste `adapters/SYSTEM_PROMPT_SINGLE_FILE.md` into **Project Instructions** (or upload the Claude zip as a skill), and optionally add `skills/texter/references/voice-profile.md` to **Project Knowledge**.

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
| Gemini Web says it cannot run scripts, or files are incompatible | A build with Python, or the whole repository, was uploaded | Remove it and upload `downloads/gemini-web/texter-gemini-web.zip`. |
| Gemini CLI does not list `texter` after installing | Open session has not reloaded the skills registry | Run `/skills reload` inside Gemini CLI, then `/skills list`. |
| `gemini skills link` fails on Windows with a symlink error | Windows Developer Mode is off for symlinks | Run `gemini skills install path/to/downloads/gemini-web/texter --scope user` instead. |
| `python` is not found or opens Python 2 on macOS/Linux | Default `python` points to Python 2 or is unaliased | Use `python3` instead (`audit_draft.py` and hooks support both). |
| Hook fails or emits nothing in Claude Code / Antigravity | Old CRLF checkout or missing Python 3 on `PATH` | Re-sync with `.gitattributes` LF endings and confirm `python3 --version` or `py -3 --version`. |

---

## What Is in This Repo

| Path | What it holds |
| :--- | :--- |
| [`SKILL.md`](SKILL.md) | One-file version for drag and drop |
| [`downloads/`](downloads) | Ready-made folder and zip for each app |
| [`skills/texter/`](skills/texter) | The skill itself, readable file by file |
| [`adapters/`](adapters) | Copy-and-paste prompt and API scripts |
| [`hooks/`](hooks), [`rules/`](rules) | Session start and rule files for coding agents |
| [`scripts/`](scripts), [`tests/`](tests) | Packaging script and automated tests |
| [`SECURITY.md`](SECURITY.md), [`ROADMAP.md`](ROADMAP.md) | Security review and plans |

---

## Coming Next

These features are planned and **not built yet**. Details sit in [ROADMAP.md](ROADMAP.md).

| Planned feature | What you would get |
| :--- | :--- |
| Safer releases | A ready-to-download file with every version, and personal profiles kept out of the repo |
| Model test results | A table showing which models keep your facts intact |
| Voice from samples | A profile built from your real writing |
| More spelling, regions and styles | Fewer misses, and new styles without code changes |

---

## Feedback

Found a bug or want a feature? Email Abdul Hadi at [abdulhadi.45879@gmail.com](mailto:abdulhadi.45879@gmail.com). Say which app you used and what happened. Please leave out private writing and passwords.

---

## Copyright

Copyright (c) 2026 Abdul Hadi Lakhpatwala. Code is under the [MIT License](LICENSE). The logo, name and brand identity are reserved; see [NOTICE.md](NOTICE.md).
