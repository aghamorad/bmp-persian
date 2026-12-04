# BMP Persian

An open-source, tool-neutral **Benign Monster Press (BMP) English-to-Persian Translation Skill Suite** (and companion Persian prose, RTL typesetting, de-AI auditing, UI design, and accessibility skills) for AI agents including Claude Code, Codex, Gemini/Antigravity, OpenCode, Cursor, and Hermes.

Built to eliminate stiff "translationese" (`بویِ ترجمه`), English SVO syntax leaks, agent instruction bloat, and mangled right-to-left (`RTL`) typography—with a lean progressive-disclosure 5-phase book pipeline, a Three-Pole Literary Persian Compass (Kinetic Narrative, Layered Periodic, Deadpan Satire), dynamic per-chapter exemplar retrieval, a 20-passage EN→FA model benchmark + blind-review generator, a SHA-256 selective-freeze chapter orchestrator, deterministic Python syntax & parity gates, and an automated 21-test regression harness.

## Included Skills

1. **`bmp-persian`** — The coalesced, contradiction-free **5-phase Benign Monster Press Persian book translation pipeline**: progressive-disclosure phase sheets (`01` Setup & `book_profile.json` → `02` Persian SOV Syntax, Three-Pole Compass & False-Friend Traps → `03` Multi-Role Adversarial Slice Review & SHA-256 Selective Freeze → `04` Typst/DOCX/EPUB Release & PDF Text-Layer Hygiene) plus:
   - **`exemplars/style_exemplars.jsonl` + `scripts/retrieve_exemplars.py`**: 24 validated master-calibrated parallel exemplars + dynamic English-trap detector that injects only the top-K relevant exemplars into each chapter brief (and mines approved local book blocks via `ingest-approved`).
   - **`benchmark/golden_20_en.jsonl` + `scripts/score_benchmark.py`**: 20-passage EN→FA literary stress test, `0–100` deterministic model leaderboard scorer, and randomized `blind-pack` generator for unbiased voice comparison.
   - **`scripts/chapter_orchestrator.py`**: Deterministic state machine (`init-book`, `prepare-slice`, `gate`, `freeze`, `verify-freeze`, `unfreeze`, `status`) enforcing SHA-256 block-level selective freeze inside `freeze_manifest.json`.
   - **Core gates**: `scripts/run_all_gates.py`, `audit_chapters_template.py`, `verify_release.py`, `lint_skills.py`, and `test_audit_suite.py` (21 tests).
2. **`natural-persian-prose`** — Canonical idiomatic, calque-free Persian syntax, morphosyntax, orthography, and BiDi craft, powered by `scripts/audit_persian.py` (a zero-dependency linter catching Unicode/ZWNJ errors, calques, broken complex predicates, false indirect-speech colons, post-verbal English tails, stranded double-`که` chains, orphaned `را`, and AI-slop pivots).
3. **`book-production`** — Print-ready PDF (Typst) and reflowable EPUB 3 (`pandoc`) book builder supporting **both Persian/RTL and English/LTR** (`binding: right`, Persian folio & footnote numerals, BiDi `#en(...)` wrapper, right-to-left EPUB progression).
4. **`avoid-ai-writing`** — Bilingual English + Persian structural AI-slop auditor and rewriter (`scripts/scan_slop.py`, `detector/`), preserving human sentence spines and scholarly/literary cadence.
5. **`anti-slop-design`** — Art direction, layout geometry, edge-case hardening (`break-ui`), mobile touch rules, and `scripts/scan_ui_slop.py`.
6. **`grandparent-ergonomics`** — **The 75-Year-Old Rule**: zero-configuration first launch, `>= 44pt` touch targets, jargon-free Persian/English UX, cursor-aware half-space (`\u200c`) typing ergonomics, 1-tap paste & connection verification, and 1-click self-updates.

---

## Quick Install

### Option 1: Install across detected AI agent stores
```bash
git clone https://github.com/aghamorad/bmp-persian.git
cd bmp-persian
chmod +x install.sh
./install.sh
```
Pass `--copy` to copy folders instead of symlinking, or `--target /path/to/skills` for a single directory.

### Option 2: Use as a Plugin
This repository includes `.claude-plugin/plugin.json` and `AGENTS.md`, so compatible harnesses can load all six skills as one bundle.

### Option 3: Drop a Single Skill Folder In
Copy any folder under `skills/` (each has a self-contained `SKILL.md` with `name` and `description` frontmatter) into your agent's skills directory.

---

## Included Deterministic Tools (Zero Extra Setup)

```bash
# 1. Initialize a book workspace & build a lean Phase 2 brief (chapter-matched glossary + top-5 style exemplars)
python3 skills/bmp-persian/scripts/chapter_orchestrator.py init-book --project-root "<book-dir>" --title "<Title>" --pole kinetic
python3 skills/bmp-persian/scripts/chapter_orchestrator.py prepare-slice --project-root "<book-dir>" --chapter CH01

# 2. Run the BMP Persian 3-gate auditor + SHA-256 selective-freeze check
python3 skills/bmp-persian/scripts/run_all_gates.py --project-root "<book-dir>" --draft-only -v

# 3. SHA-256 lock approved chapters/blocks & inspect book-wide progress
python3 skills/bmp-persian/scripts/chapter_orchestrator.py freeze --project-root "<book-dir>" --chapter CH01 --note "Passed blind critic"
python3 skills/bmp-persian/scripts/chapter_orchestrator.py status --project-root "<book-dir>"

# 4. Benchmark candidate models on the Golden 20 passages + create a randomized blind review packet
python3 skills/bmp-persian/scripts/score_benchmark.py compare model_a.md model_b.md
python3 skills/bmp-persian/scripts/score_benchmark.py blind-pack model_a.md model_b.md --out blind.md --key-out key.json

# 5. Self-lint skills, verify byte budgets/links/privacy, and run all 21 regression tests
python3 skills/bmp-persian/scripts/lint_skills.py

# 6. Audit any standalone Persian file or folder for calques, script leaks, ZWNJ, and SOV syntax traps
python3 skills/natural-persian-prose/scripts/audit_persian.py path/to/persian.md --strict -v

# 7. Scan English or Persian prose for structural AI-slop patterns
python3 skills/avoid-ai-writing/scripts/scan_slop.py path/to/draft.md --lang auto --context academic

# 8. Build an RTL Persian (or LTR English) print PDF + EPUB 3
#    Requires Typst >= 0.15 and Pandoc >= 3.2
python3 skills/book-production/scripts/build.py --project examples/persian-translation-and-typesetting
```

---

## Example Included (`examples/persian-translation-and-typesetting/`)

Inspect `examples/persian-translation-and-typesetting/` for a side-by-side English source (`source_en.md`) and natural Persian translation (`manuscript/body.md` + `meta.typ`) demonstrating:
- Indirect speech tense retention (`گفت خسته است`, not backshifted `بود`)
- Singular verbs for inanimate plural subjects (`برگ‌هایِ پاییزی ریخت و سال‌هایِ آرام گذشت`)
- Resumptive pronouns inside `که` relative clauses (`خانه‌ای که در آن زندگی کرده بود`)
- Condition/cause-first clause ordering (`چون از درگیری بیزار بود، دست در جیب کرد`)
- Impersonal 3rd-person plural & active verbs instead of `توسطِ` passives
- Pre-posed colon dialogue (`آهسته گفت: «...»`) instead of post-posed English tags
- Clean RTL Typst PDF + EPUB 3 compilation with Persian footnote numerals (`۱`) and BiDi-safe Latin citations.

---

## Font Recommendations for Persian Typesetting

For cross-platform open-source builds (macOS, Linux, Windows), install free Google Fonts / SIL fonts:
- **Modern editorial, syllabi, & screen docs:** [`Vazirmatn`](https://fonts.google.com/specimen/Vazirmatn)
- **Classic literary & scholarly print:** [`Amiri`](https://fonts.google.com/specimen/Amiri) or [`Noto Naskh Arabic`](https://fonts.google.com/noto/specimen/Noto+Naskh+Arabic) paired with `EB Garamond` or `Liberation Serif` for Latin citations.

---

## Credits & License

- Curated and authored by **Morad Moazami** ([`@aghamorad`](https://github.com/aghamorad)) for **Benign Monster Press** (`نشرِ هیولایِ خوش‌خیم`).
- `skills/avoid-ai-writing` incorporates and adapts MIT-licensed work recorded in `skills/avoid-ai-writing/UPSTREAM.json` and `skills/avoid-ai-writing/LICENSE`.
- Released under the [MIT License](LICENSE).
