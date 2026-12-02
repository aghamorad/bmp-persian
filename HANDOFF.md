# English-to-Persian Translation Skill — Handoff Notes

- **Purpose:** Public open-source skill bundle (`https://github.com/aghamorad/english-to-persian-translation-skill`) packaging sanitized, universally portable versions of `persian-translation`, `natural-persian-prose`, `book-production` (RTL + LTR), `avoid-ai-writing`, `anti-slop-design`, and `grandparent-ergonomics`.
- **Verified Checks (2026-12-02):**
  - `skills/natural-persian-prose/scripts/audit_persian.py` passed (`0 errors/calques`, `0 warnings`) on `examples/persian-translation-and-typesetting/manuscript`.
  - `skills/book-production/scripts/build.py --project examples/persian-translation-and-typesetting` built valid `book.pdf` (`qpdf --check` passed, visually verified pages 3 & 6 via PNG render) and valid RTL `book.epub` (`dir="rtl"`, `page-progression-direction="rtl"`).
  - Privacy grep confirmed zero local machine paths or private references across the repository.
- **Next Concrete Action:** When updating any skill, re-run `audit_persian.py`, `scan_slop.py`, and `build.py` on `examples/persian-translation-and-typesetting`, then push to `origin/main`.
