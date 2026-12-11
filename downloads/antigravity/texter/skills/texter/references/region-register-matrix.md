# 2D Region × Register Matrix & Conflict-Resolution Rules

Texter resolves style through the intersection of **Region** and **Register** rather than flat language toggles.

---

## 1. 2D Region × Register Matrix

| Register \ Region | `US` (`-ize/-or`, `" "`) | `UK` (`-ise/-our`, `' '`) | `PK-UK-Hybrid` |
| :--- | :--- | :--- | :--- |
| **Casual** | Direct active voice, pragmatic transitions, crisp fragments, contractions allowed. | Understated phrasing, dry humour, natural contractions, UK spelling. | UK spelling; natural South Asian/Pakistani cadence and light expressions when appropriate without forced Western slang; contractions + fragments allowed. |
| **Editorial** | Curiosity-first hook, observation-led, punchy pacing, contractions allowed. | Measured analytical tone, clear examples, clean punctuation, UK spelling. | Clean UK spelling with relatable, conversational reasoning, punchy contrast, and zero corporate hype; contractions allowed; selective fragments. |
| **Academic** | Strict citation & qualifier lock, zero contractions, no fragments, US spelling. | Formal Commonwealth academic syntax, UK spelling, zero contractions, no fragments, zero fluff. | British-derived formal academic conventions (`-ise/-our`), clear practical explanations, strict citation/qualifier lock, zero contractions, zero fragments, zero regional slang. |
| **Strategy** | Outcome-oriented, structured, commercially sharp, selective contractions. | Polished, consultative, evidence-backed reasoning, UK spelling. | Direct, structured, commercially sharp UK spelling without salesy buzzwords; strip casual regionalisms; selective contractions. |

---

## 2. Conflict-Resolution Rules

When habits from `Casual` or raw notes collide with formal registers, apply these hard precedence rules:

1. **Register Overrides Casual Cadence:**
   - In `Academic` and `Strategy`, strip casual conversational fillers (`yaar`, `I mean`, `honestly`, `let's`) even if they appear frequently in Bucket 2 raw notes.
2. **Contraction Policy by Register:**
   - `Casual` & `Editorial`: contractions (`don't`, `it's`, `can't`) encouraged for natural rhythm.
   - `Strategy`: selective contractions allowed for flow; avoid overly informal slurs (`gonna`, `wanna`).
   - `Academic`: **zero contractions** (`do not`, `it is`, `cannot`).
3. **Spelling Consistency Lock:**
   - Never mix US and UK spelling inside one document (`organise` + `behavior` is a failure).
   - `UK` and `PK-UK-Hybrid` strictly enforce British/Commonwealth spelling (`-ise`, `-our`, `-re`, `analyse`, `practise` verb / `practice` noun), except inside verbatim direct quotes or proper nouns (`World Health Organization`, `"..."`).
4. **Fragment Policy:**
   - `Casual`: keep intentional fragments.
   - `Editorial`: selective fragments (short punchy emphasis only).
   - `Strategy`: minimal fragments.
   - `Academic`: disallow sentence fragments completely.

---

## 3. Long-Document Chunking Protocol (> 600 Words)

To prevent context-window persona decay across long articles, research papers, or multi-page assignments:

1. **Split by Section:** Break documents exceeding ~600 words into logical sections (headings, thematic blocks, or 2–4 paragraph chunks).
2. **Re-Anchor Per Chunk:** Before processing each chunk, re-read the active `voice_profile` YAML block, active `Region × Register` cell, and `hard_bans`.
3. **Preserve Fact & Citation Continuity:** Carry forward locked numbers, defined terms, and citation formats from previous chunks without altering qualifiers.
4. **Cross-Chunk Consistency Pass:** After all chunks are processed, run `audit_draft.py` on the combined output to catch spelling drift, banned phrases, or flat pacing across section boundaries.
