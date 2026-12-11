# Texter Roadmap

Proposed order of work. Nothing here is built yet.

| Phase | Work | Done when |
| :--- | :--- | :--- |
| 1. Release safety (v2.3) | GitHub Actions running the tests on Linux, macOS and Windows; tagged releases with the upload zip attached; move calibrated profiles out of the tracked file by default | A failing test blocks a release, and a calibrated profile cannot be committed by accident |
| 2. Prove it works (v2.4) | A set of sample drafts with expected facts; score several models for fact preservation, banned phrases and spelling | The README can say which models were tested, with results |
| 3. Better voice match (v2.5) | Calibration from real writing samples: measure sentence length, contractions and favourite connectors | Two different writers get measurably different profiles |
| 4. Wider coverage (v3.0) | Fuller US and UK spelling data, a proper YAML subset parser, more registers and regions as data files | Adding a register or region needs no code change |
