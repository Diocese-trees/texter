# Security Review: Texter 2.2

Reviewed 11 December 2026 with AI assistance (Claude). Scope: every tracked source file, the contents of `texter.skill`, and a pattern search of the git history for common key formats. This is a code review with local tests, not a penetration test or an independent certification.

## Fixed in 2.2

| Severity | Finding | Fix |
| :--- | :--- | :--- |
| Medium | The session hook's tag filter could be bypassed: a nested or control-character-split string rebuilt the closing anchor tag or a code fence after filtering. | Control characters are removed first, then `<` and code fences are replaced. |
| Medium | A draft with many unclosed `[VERIFY:` tags made `audit_draft.py` run in quadratic time (160 KB took 14 seconds). | The tag pattern is now bounded. |
| Low | `--file` trusted the reported file size, so an endless device such as `/dev/zero` was read without limit. | Only regular files are accepted and reads are capped. |
| Low | The session hook read a whole profile into memory before truncating it. | It reads at most 8 KB. |
| Privacy | The Gemini example stored interactions on the server by default. | Storage is now opt-in. The example was later removed. |

## Open risks

- **Antigravity hook path (unverified):** the root `hooks.json` runs `python hooks/session_start.py` by relative path. Antigravity's hook documentation does not say which folder hooks run in. If it is the open project, a malicious project could supply its own `hooks/session_start.py`. Before opening untrusted projects, edit the command to use the full path of your installed copy, or remove the hook.
- **Project-relative audit command:** the agent rule files ask the model to run `skills/texter/scripts/audit_draft.py` relative to the project. In an untrusted repository, check that file before approving the command.
- **Prompt injection:** `<source_text>` quarantine is an instruction to the model, not an enforced boundary. No prompt can guarantee a model ignores hostile text.
- **Personal data:** `from now on` updates can write into the tracked `voice-profile.md`. Do not commit a calibrated profile.
- **Third-party providers:** API adapters send your draft to the provider you configure, under that provider's retention terms.

## Reporting

Open a GitHub issue without sensitive details and ask for a private contact.
