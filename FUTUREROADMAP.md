# Texter Future Roadmap

Planned work, in order. **Nothing in the "Next" and "Later" sections is built yet.** What exists today is listed in [FEATURESET.md](FEATURESET.md). Version numbers are targets, not promises.

## Principles

1. **Instructions first.** Texter must work as plain Markdown in any chat app. Code is an optional extra, never a requirement.
2. **Facts never change.** A rewrite may change voice, never numbers, dates, names, citations or hedges.
3. **Say what was tested.** The README only claims support for an app or model once it has been tried and the result is recorded.
4. **Nothing personal in the repo.** A calibrated voice profile is private data and must not be committed or packaged.

## Known gaps today

| Gap | Why it matters |
| :--- | :--- |
| No download has been test-installed in the real apps (Claude, Gemini, Antigravity, ChatGPT) | A format change by an app could break an upload without anyone noticing |
| No scoring of rewrites on any model | "Works with any LLM" is untested for quality |
| Spelling lists and the profile parser are small and hand-written | Misses and false alarms in the auditor |
| Antigravity startup hook path is unverified ([SECURITY.md](SECURITY.md)) | The hook is left out of that download |
| Built zips and folders are committed to the repo | Every change touches many copies; the repo carries the same skill about ten times |
| "Texter" name and logo have no trademark check | Possible clash with existing products |

## Next

| Phase | Work | Done when |
| :--- | :--- | :--- |
| **1. Verify installs (v2.3)** | Upload each download to its app and record the steps, date and result; fix anything an app rejects; add screenshots to the README | Every row of the install table says "tested on <date>" or "untested" |
| **2. Release safety (v2.4)** | Tagged releases with the zips attached as release files; stop committing built zips; keep calibrated profiles in `PLUGIN_DATA` only; block commits of a calibrated profile | A failing test blocks a release, and a calibrated profile cannot be committed by accident |
| **3. Prove it works (v2.5)** | A set of sample drafts with expected facts; score several models on fact preservation, banned phrases, spelling and sentence variety; publish the table | The README names which models were tested, with results and the date |
| **4. Better voice match (v2.6)** | Build a profile from real writing samples: sentence length, contractions, favourite connectors, reasoning order; show a before and after | Two different writers get measurably different profiles |
| **5. Wider coverage (v3.0)** | Move spelling data and region and register rules into data files; replace the hand-written profile parser with a strict, tested one; add Canadian, Australian and Indian English | Adding a region or register needs no code change |

## Later (ideas, not committed)

- **More languages:** Urdu and Roman Urdu support for the Pakistani-English hybrid, with a native speaker reviewing the rules.
- **Diff view:** a clear, optional list of what changed and why, for every mode.
- **Citation guard:** warn when a rewrite touches a quoted passage or reference.
- **Length targets:** rewrite to a word limit without losing facts.
- **Plain-text voice export:** one file that holds your profile, so you can carry it between apps.
- **Editor add-ons:** a small extension for a code editor or browser, only if people ask.
- **Accessibility:** large-print and screen-reader-friendly versions of the guides.

## Not planned

- Sending your writing anywhere by default. Local scripts stay offline.
- Claiming a text is "undetectable" as AI. Texter edits style; it does not promise to beat detectors.
- Inventing facts or sources to make a draft sound better.

## How to suggest something

Email [abdulhadi.45879@gmail.com](mailto:abdulhadi.45879@gmail.com) with the app you use, what you tried and what happened. Leave out private writing and passwords.
