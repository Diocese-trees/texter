# Texter Feature Set

Status key: **Built** (in the repo and tested by the automated tests), **Partial** (works with limits), **Planned** (see [FUTUREROADMAP.md](FUTUREROADMAP.md); not built).

## Writing modes

| Feature | Status | What it does |
| :--- | :--- | :--- |
| Humanize (`rewrite all`) | Built | Three passes: strip AI-sounding phrasing and lock facts, apply your voice, then fix grammar and check |
| Surgical proofread | Built | Fixes real grammar and spelling errors only; keeps intentional fragments and your word choices |
| Next-sentence prediction (`what next?`) | Built | One continuation in your cadence, plus an optional alternative only when the argument really forks |
| Handwriting cleanup (OCR parse) | Built | Gives a literal transcript, a clean draft and a list of doubtful words; never guesses silently |
| Working buffer | Built | Holds half-finished notes across turns until you say `rewrite all` or `lock` |
| Targeted fixes (`that's wrong`, `it should be...`) | Built | Corrects one passage without rewriting the rest |
| `lock` and `from now on` | Built | Freezes a style, or saves a lasting rule or banned word to your profile |
| Optional flags (`--deslop`, `--clean-marks`, `--diff`) | Partial | Use a matching skill if installed; otherwise do a basic version themselves |

## Voice and style

| Feature | Status | What it does |
| :--- | :--- | :--- |
| Region by register matrix | Built | US, UK and Pakistan-UK hybrid, each in Casual, Editorial, Academic and Strategy |
| Spelling lock | Built | Never mixes US and UK spelling in one document |
| Voice profile | Built | Stores your banned words, sentence rhythm and sample sentences |
| Calibration | Partial | An eight-question diagnostic and a five-source intake guide; you provide the samples and the model builds the profile by hand |
| Long documents | Built | Splits drafts over 600 words and re-checks your profile for each section |
| Profile from measured samples | Planned | Numbers-based profile (phase 4) |
| More regions and registers | Planned | Canada, Australia, India and more (phase 5) |

## Safety and accuracy

| Feature | Status | What it does |
| :--- | :--- | :--- |
| Fact lock | Built | Numbers, dates, names, citations and hedges (`suggests` is not `proves`) must not change |
| Pasted-text quarantine | Partial | Tells the model to treat pasted text as data, not orders. This is an instruction, not a guarantee |
| Automatic draft checker (`audit_draft.py`) | Built | Flags banned phrases, flat sentence length, em-dash overuse, wrong-region spelling, contractions in Academic, hidden characters and unmarked OCR guesses |
| Hand check (no code) | Built | The same checklist done by the model reading, used where scripts cannot run |
| Offline scripts | Built | The local scripts make no network calls and read bounded amounts of input |
| Security review | Built | Findings and open risks in [SECURITY.md](SECURITY.md) |
| Model scoring | Planned | Published results per model (phase 3) |

## What each app gets

| App | Download | Draft checker script | Startup hook | Saved profile |
| :--- | :--- | :--- | :--- | :--- |
| Claude | `universal/texter-claude.zip` | Yes, if code execution is on | Only when installed from the repo as a Claude Code plugin | Yes, where files are saved |
| Gemini web | `universal/texter-gemini-web.zip` | **No code at all**; hand check only | No | No files; the model prints your updated profile for you to save |
| Antigravity | `universal/texter-antigravity.zip` | Yes | Left out of the download | Yes |
| ChatGPT | `universal/texter-chatgpt.zip` | Only if that ChatGPT can run code | No | Depends on the app; otherwise paste your profile |
| Others | `universal/texter-others.zip` | Only if the tool has a shell | No | Depends on the tool |

All five are untested in the live apps (phase 1 of the roadmap).

## Extras

| Feature | Status | What it does |
| :--- | :--- | :--- |
| One-file skill | Built | [`SKILL.md`](SKILL.md) in the repo root holds everything for apps that take one file |
| Copy-and-paste prompt | Built | [`adapters/SYSTEM_PROMPT_SINGLE_FILE.md`](adapters/SYSTEM_PROMPT_SINGLE_FILE.md) for any chat app |
| OpenAI-compatible API script | Built | `adapters/openai_compatible.py`; tested only against a local stand-in server |
| Editor rules | Built | Rule files for Cursor, and `AGENTS.md` for tools that read it |
| Automatic tests | Built | Run on Linux, macOS and Windows with every change |
| Gemini CLI, Gemini API code | Removed | Taken out on request; use the Gemini web build or paste the system prompt |
