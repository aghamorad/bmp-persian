# BMP Persian — Handoff Notes

- **Purpose:** Public open-source skill + deterministic engine bundle (`https://github.com/aghamorad/bmp-persian`) packaging sanitized, universally portable versions of **`bmp-persian`** (v2.1.0: coalesced 5-phase Benign Monster Press Persian book translation pipeline, Three-Pole Literary Persian Compass, 24-exemplar dynamic style retriever, Golden 20-passage EN→FA model benchmark + blind-pack generator, SHA-256 selective-freeze chapter orchestrator), `natural-persian-prose` (`audit_persian.py`), `book-production` (RTL + LTR), `avoid-ai-writing`, `anti-slop-design`, and `grandparent-ergonomics`.
- **Verified Checks (2026-12-04):**
  - `python3 skills/bmp-persian/scripts/lint_skills.py` passed (`0` contradictions, `0` private/local machine paths across 24 scanned files, all byte budgets & links green, **21/21 regression tests passed**).
  - `python3 skills/bmp-persian/scripts/retrieve_exemplars.py validate` passed (24/24 exemplars clean, `0` errors, `0` syntax warnings).
  - `python3 skills/bmp-persian/scripts/score_benchmark.py score skills/bmp-persian/benchmark/reference_gold_fa.md --min-score 100` scored **`100.0 / 100`** (`0` errors, `0` warnings, `0` parity issues, `0` slop hits).
  - `python3 skills/natural-persian-prose/scripts/audit_persian.py examples/persian-translation-and-typesetting/manuscript --strict` passed (`0 errors/calques`, `0 warnings`).
  - `python3 skills/book-production/scripts/build.py --project examples/persian-translation-and-typesetting` built valid RTL `book.pdf` and `book.epub`.
- **Next Concrete Action:** When updating any skill, exemplar, benchmark, or script, run `python3 skills/bmp-persian/scripts/lint_skills.py`, verify the sample build if typesetting changed, and push to `origin/main`.
