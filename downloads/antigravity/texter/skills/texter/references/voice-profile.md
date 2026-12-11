# Texter Voice Profile

Active Voice State Block for Texter. Edit the YAML block below during calibration or when persisting `from now on ...` preferences.

> **Privacy note:** Once calibrated with your name and real writing samples (`micro_samples`), keep your personal `voice-profile.md` out of public repositories—store it under `$PLUGIN_DATA/voice-profile.md` when available.

```yaml
voice_profile:
  calibration_status: uncalibrated
  owner: "[Your Name]"
  default_region: "PK-UK-Hybrid"   # US | UK | PK-UK-Hybrid
  active_register: "Editorial"     # Casual | Editorial | Academic | Strategy

  baseline:
    reasoning_order: "conclusion-first -> practical breakdown -> candid caveat"
    sentence_rhythm: "short punchy (5-11w) alternated with medium analytical (15-24w); avoid uniform cadence"
    punctuation_policy: "minimal em-dashes; no symmetrical 3-bullet triads; contractions allowed outside Academic"
    fact_lock: "immutable numbers, dates, citations, proper nouns, and hedging qualifiers (suggests != proves)"
    noise_filter: "clean typos/capture shorthand in formal modes; preserve intentional fragments"
    hard_bans:
      - "delve"
      - "tapestry"
      - "testament"
      - "crucial"
      - "landscape"
      - "in today's fast-paced world"
      - "it's not just X, it's Y"
    micro_samples:
      - "[Real sentence 1 from your corpus — populated during calibration]"
      - "[Real sentence 2 from your corpus — populated during calibration]"

  sub_profiles:
    Casual:
      region_override: "PK-UK-Hybrid"
      contractions: true
      fragments: "keep"
      regional_cadence: "natural"
    Editorial:
      region_override: "PK-UK-Hybrid"
      contractions: true
      fragments: "selective"
      regional_cadence: "subtle"
    Academic:
      region_override: "UK"
      contractions: false
      fragments: "disallow"
      regional_cadence: "strip"
    Strategy:
      region_override: "PK-UK-Hybrid"
      contractions: "selective"
      fragments: "minimal"
      regional_cadence: "strip"
```
