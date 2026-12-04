# BMP Persian — Universal Agent Entry Point

Load the matching skill folder from `skills/<skill-name>/SKILL.md`:

- **BMP Persian end-to-end book translation, SOV syntax & deterministic QA:** `skills/bmp-persian/SKILL.md` (with `scripts/run_all_gates.py`, `scripts/audit_chapters_template.py`, `scripts/verify_release.py`, `scripts/lint_skills.py`, `scripts/test_audit_suite.py`)
- **Natural Persian prose, SOV syntax & deterministic linter:** `skills/natural-persian-prose/SKILL.md` (with `scripts/audit_persian.py`)
- **Book PDF & EPUB 3 production (RTL & LTR):** `skills/book-production/SKILL.md`
- **De-AI writing & bilingual slop audit (EN + FA):** `skills/avoid-ai-writing/SKILL.md` (with `scripts/scan_slop.py`)
- **UI/UX design quality & visual craft:** `skills/anti-slop-design/SKILL.md` (with `scripts/scan_ui_slop.py`)
- **Senior-friendly UX & accessibility (75-Year-Old Rule):** `skills/grandparent-ergonomics/SKILL.md`
