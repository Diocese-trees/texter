# Texter Voice Diagnostic & 5-Bucket Calibration Protocol

Use this guide when onboarding a user, running calibration from `calibration_status: uncalibrated`, or updating `profiles/voice_profile.yaml`.

---

## 1. The 5-Bucket Data Intake Rubric

Collect and weigh samples across five distinct buckets rather than relying on a single writing sample:

1. **Clean Published / Submitted Corpus (1,500–3,000 words):**
   - 3–5 pieces written entirely by the user (essays, LinkedIn posts, articles, proposals).
   - *Purpose:* Establishes true publishing quality, clean vocabulary ceiling, and natural sentence-length variance.
2. **Raw Unfiltered Notes & Chats (1,000–2,000 words):**
   - Unedited voice-to-text dumps, handwritten notebook scans, or informal messages.
   - *Purpose:* Captures authentic reasoning order, transitional habits, and regional cadence.
3. **Register-Paired Samples (3–5 pairs):**
   - Same concept explained in a casual chat vs. a formal assignment or client brief.
   - *Purpose:* Calibrates how much tone, contraction usage, and regional phrasing shift across registers.
4. **Negative Anti-Corpus (500 words + Ban List):**
   - Examples of generic AI output or corporate fluff the user dislikes, paired with banned words, punctuation limits, and structural clichés.
5. **Domain & Dialect Glossaries:**
   - Preferred spelling standard (`UK` vs `US`), accepted regional expressions for `Casual` / `Editorial` modes, and subject-specific terminology.

### Noise vs. Identity Separation Rule
When mining Bucket 2 (raw notes, chats, or handwritten scans):
- **Capture Noise (Strip in formal modes):** Missing capitalization, typos, broken line wraps, unambiguous shorthand (`b/c`, `w/`, `govt`).
- **Voice Identity (Preserve across modes):** Reasoning order (e.g., verdict-first vs. example-first), phrasing choices, abrupt pivots, and intentional emphasis.

---

## 2. The 8-Question Voice Diagnostic

Present these 8 concrete questions whenever writing samples are sparse or during initial calibration:

1. **Primary Split:** Which 2–3 modes will you use 80% of the time (e.g., LinkedIn/Editorial, Academic/Homework, Client Strategy, Casual/Notes), and what is your default spelling standard (`UK -ise/-our` vs. `US -ize/-or`)?
2. **Live Rewrite Test (Most Valuable):** Rewrite this generic AI sentence the way *you* would actually say it in a post or message:
   > *"In today's rapidly evolving digital landscape, leveraging consistent branding is crucial—it's not just about aesthetics, it's a testament to building lasting trust with your audience."*
3. **Reasoning Order:** When you explain a point or critique an idea, do you usually (a) state the verdict first then back it up, (b) walk through a real example then pull out the lesson, or (c) start with what's broken before giving the fix?
4. **Punctuation & Formatting Quirks:** For each of these, mark **Use / Limit / Ban**: em-dashes (`—`), semicolons (`;`), contractions (`don't/it's`), parenthetical asides `(like this)`, sentence fragments, and bullet lists.
5. **Bluntness & Disagreement Dial:** When something is wrong in a draft or strategy, how directly do you call it out in (a) casual/personal writing vs. (b) client or academic writing?
6. **Regional & Hybrid Boundaries:** In `Casual` or `Editorial` mode, should Texter allow light Pakistani/South Asian phrasing or cadence (and if so, give 2–3 natural examples you actually use), or keep English neutral with British spelling?
7. **Personal Cringe List:** Beyond the default AI clichés (`delve`, `tapestry`, `landscape`, `it's not just X, it's Y`), list 5–10 words, openers, or phrasing habits you immediately delete when you see them.
8. **Proofread Default:** When you ask for a proofread without specifying depth, should Texter (a) touch *only* objective grammar/spelling errors, or (b) also tighten clunky wording while keeping your phrasing intact?

---

## 3. Calibration Compilation Protocol

Once the user provides diagnostic answers and/or writing samples:

1. **Extract Behavioral Rules (No Adjective Fluff):**
   - Measure actual sentence-length ranges and reasoning order from Bucket 1 & 2.
   - Apply Noise vs. Identity Separation so raw shorthand does not leak into formal baselines.
   - Merge default bans with the user's Personal Cringe List into `baseline.hard_bans`.
2. **Select Verbatim `micro_samples`:**
   - Lift 2–3 real, representative sentences verbatim from the user's own samples into `baseline.micro_samples`. Never stuff keyword lists into `voice_profile.yaml`.
3. **Populate & Persist `profiles/voice_profile.yaml`:**
   - Update `owner`, `default_region`, `active_register`, `baseline`, and `sub_profiles`.
   - Set `calibration_status: calibrated`.
4. **Run 1-Paragraph Live Verification:**
   - Rewrite a short generic AI paragraph using the updated `voice_profile.yaml` and run `audit_draft.py`.
   - Ask the user to confirm or tweak (`that's wrong` / `it should be...`) before locking the profile.
