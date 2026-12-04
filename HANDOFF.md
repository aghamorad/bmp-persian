# BMP Persian — Handoff Notes

- **Purpose:** Public open-source skill bundle (`https://github.com/aghamorad/bmp-persian`, formerly `english-to-persian-translation-skill`) packaging sanitized, universally portable versions of **`bmp-persian`** (coalesced 5-phase Benign Monster Press Persian book translation pipeline), `natural-persian-prose` (shared SOV syntax & `audit_persian.py` engine), `book-production` (RTL + LTR), `avoid-ai-writing`, `anti-slop-design`, and `grandparent-ergonomics`.
- **Verified Checks (2026-12-04):**
  - `python3 skills/bmp-persian/scripts/lint_skills.py` passed (`0` contradictions, `0` private/local machine paths, all byte budgets & links green, 16/16 regression tests passed).
  - `python3 skills/natural-persian-prose/scripts/audit_persian.py examples/persian-translation-and-typesetting/manuscript --strict` passed (`0 errors/calques`, `0 warnings`).
  - `python3 skills/book-production/scripts/build.py --project examples/persian-translation-and-typesetting` built valid RTL `book.pdf` and `book.epub`.
- **Next Concrete Action:** When updating any skill, run `python3 skills/bmp-persian/scripts/lint_skills.py`, `audit_persian.py`, `scan_slop.py`, and `build.py` on `examples/persian-translation-and-typesetting`, then push to `origin/main`.
