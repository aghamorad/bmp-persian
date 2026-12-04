---
name: bmp-persian
description: BMP Persian — Benign Monster Press (نشرِ هیولایِ خوش‌خیم) end-to-end
  English-to-Persian book translation pipeline with strict Persian SOV syntax, 1:1
  block fidelity, unified Python syntax+parity gates, parallel adversarial slice
  reviews, selective freeze, and RTL Typst/DOCX/EPUB production.
---

# BMP Persian — Benign Monster Press Persian Book Translation Pipeline

Execute a complete Benign Monster Press (`نشرِ هیولایِ خوش‌خیم`) English-to-Persian book translation, critical apparatus, and print/digital release in **five isolated, self-verifying phases**.

## Non-Negotiable Primacy Rules (Read First — Every Run)

1. **Progressive Disclosure Only — NEVER Front-Load Every Reference**: Load **only** the single reference file for your current phase so working memory stays focused on Persian syntax and source accuracy.
2. **Draft in True Persian SOV Syntax**: Place `Condition/Time → Place → Manner/Purpose → Object+را → Finite Verb`. Never hang post-verbal English tails (`برایِ...`, `با...`, `به...`, `هنگامی که...`), never split `X است و Y` across the verb, never split complex predicates (`صدایِ من را نمی‌زند` → `من را صدا نمی‌زند`), never use post-posed dialogue/thought tags (`...، گفت.`), and never put a direct-speech colon (`گفت:`) before indirect speech (`گفت که...`).
3. **1:1 Source Fidelity & Zero Unprinted Interpolations**: Maintain 1:1 `[BLOCK_ID]` coverage across 100% of sections (front matter through back matter), 1:1 clause-aligned `—`, `[...]`, `(...)`, `fa_excl <= en_excl`, imperial units (`مایل`), and `book_profile.json` calendar rules. Zero placeholders, zero silent corrections, zero inline parenthetical glosses.
4. **Two-Channel Note Boundary (Resolved — Zero Ambiguity)**:
   - **`{{FN_FA:...}}`** (bottom-of-page): brief original-term/acronym/wordplay notes attached **directly on the annotated word**—even mid-sentence at a PDF page turn (never pushed to the next page's block, never at block index `0`, never splitting ezafe `ِ{{FN_FA:`, always prefixed in Persian, never ending with `#en[...].`).
   - **`Translator Critical Endnotes.md`** (back-matter): substantive historical/editorial commentary, explicitly tagging external context separately from the author's text.
5. **Hard Automated Gates Before Any Sign-Off**: Never improvise regexes. Run `scripts/run_all_gates.py` (which executes the unified BMP + Persian syntax auditor, AI-slop scanner, and release verifier) plus parallel slice-by-slice independent review and visual PNG inspection.
6. **Zero Spot-Fix Drift**: Any lexical, contextual-transliteration, gesture, title, or syntax rule refined on one block MUST be swept across **100% of chapters and apparatus** in the same turn and added to `book_profile.json`.

---

## 5-Phase Execution Map (Load ONLY One Reference Per Phase)

| Phase | Goal | Load ONLY This Reference | Mandatory Exit Gate |
| :--- | :--- | :--- | :--- |
| **Phase 1: Setup & Lock** | Run `chapter_orchestrator.py init-book`, extract 100% blocks + images, bundle fonts, lock `book_profile.json` (`primary_pole`) & `Master Glossary.md`. | [01-setup-glossary-and-profile.md](references/01-setup-glossary-and-profile.md) | `Source Alignment.csv` 100% inventoried; `book_profile.json`, `freeze_manifest.json` & `Master Glossary.md` locked; fonts in `Editorial Archive/Source/Fonts/`. |
| **Phase 2: Pure Translation** | Run `chapter_orchestrator.py prepare-slice` for each chapter (injects ONLY chapter-matched glossary terms + top-5 Three-Pole exemplars), then translate cleanly. | [02-syntax-voice-and-fidelity.md](references/02-syntax-voice-and-fidelity.md) | 100% blocks translated in `Editorial Archive/Chapter Drafts/*_Persian.md` with locked BMP ZWNJ (`اینجا`/`آنجا`/`بی‌آنکه`/`همه‌چیز`/`به‌شدّت`), SOV syntax, and living Iranian verbs. |
| **Phase 3: Automated Gate** | Catch 100% of mechanical, parity, orthography, calque, AI-slop, freeze-guard, and regex-detectable syntax leaks deterministically. | *(None — run script & fix flagged lines)* | `run_all_gates.py --project-root <dir> --draft-only -v` exits `0` (`HARD VIOLATIONS: 0`, `FREEZE VERIFY: PASS`, syntax/slop warnings resolved). |
| **Phase 4: Adversarial Review & Freeze** | Break single-agent anchoring via parallel 4–6 slice audits (Bilingual Fidelity + Blind Monolingual Persian Critic + Apparatus/Fact), SHA-256 `freeze` validated chapters, and candid Editorial Report. | [03-adversarial-review-and-freeze.md](references/03-adversarial-review-and-freeze.md) | 100% blocks read by independent roles; validated sections SHA-256 locked via `chapter_orchestrator.py freeze`; Editorial Report saved; `--draft-only` gate re-passed. |
| **Phase 5: Build & Release** | Compile `Print Interior.pdf` (`6×9 in` RTL + `repair_typst_pdf_text_layer`), `Clean.docx` (styles, TOC, native footnotes, plates), `Ebook.epub`, `Companion.md`, `SHA256SUMS.txt`. | [04-typesetting-and-release.md](references/04-typesetting-and-release.md) | `run_all_gates.py --project-root <dir> -v` exits `0` (`ALL-GATES RESULT: PASS`); sample `150 DPI` PNGs visually verified; `HANDOFF.md` + checksums updated. |

---

## Deterministic Gate Commands (Portable Scripts)

Run from the repository root (or using the path where `bmp-persian` is installed):

- **During Drafting / Post-Review (Gates 1 + 2: Manuscript + Persian Syntax + AI-Slop)**:
  ```bash
  python3 skills/bmp-persian/scripts/run_all_gates.py --project-root "<book-dir>" --draft-only -v
  ```
- **Before Final Release (Gates 1 + 2 + 3: Adds Fonts, `qpdf`, `0` `Libertinus`, DOCX/EPUB XML, Page-Count Parity & `SHA256SUMS.txt`)**:
  ```bash
  python3 skills/bmp-persian/scripts/run_all_gates.py --project-root "<book-dir>" -v
  ```
- **Strict Syntax Mode** (treat Persian syntax warnings as hard failures):
  ```bash
  python3 skills/bmp-persian/scripts/audit_chapters_template.py --project-root "<book-dir>" --strict-syntax -v
  ```
- **Beyond-Skills Orchestration, Exemplar Injection & Model Benchmark**:
  ```bash
  # 1. Initialize book workspace + book_profile.json + freeze_manifest.json:
  python3 skills/bmp-persian/scripts/chapter_orchestrator.py init-book --project-root "<book-dir>" --title "<Title>" --pole kinetic
  # 2. Build a lean Phase 2 drafting brief (chapter-matched glossary + top-5 style exemplars + freeze guard):
  python3 skills/bmp-persian/scripts/chapter_orchestrator.py prepare-slice --project-root "<book-dir>" --chapter CH01
  # 3. SHA-256 lock approved blocks/chapters (enforced automatically by run_all_gates.py):
  python3 skills/bmp-persian/scripts/chapter_orchestrator.py freeze --project-root "<book-dir>" --chapter CH01 --note "Passed blind critic"
  # 4. Inspect book-wide progress & freeze integrity in 1 second:
  python3 skills/bmp-persian/scripts/chapter_orchestrator.py status --project-root "<book-dir>"
  # 5. Benchmark candidate models (0–100 score + blind A/B packet) before choosing a translator:
  python3 skills/bmp-persian/scripts/score_benchmark.py compare model_a.md model_b.md
  ```
- **Self-Test This Skill & All Regression Tests**:
  ```bash
  python3 skills/bmp-persian/scripts/lint_skills.py
  ```

---

## Companion Skills & Deep References

- **Standalone Persian prose & linter**: `skills/natural-persian-prose/SKILL.md` (`scripts/audit_persian.py`)
- **RTL/LTR Typst & EPUB book builder**: `skills/book-production/SKILL.md`
- **Bilingual AI-slop scanner**: `skills/avoid-ai-writing/SKILL.md` (`scripts/scan_slop.py`)
- **Export integrity & empirical calibration**: [persian-arabic-export-integrity.md](references/persian-arabic-export-integrity.md) and [ai-literary-translation-evidence-and-calibration.md](references/ai-literary-translation-evidence-and-calibration.md)
- **Historical errata lookup (do NOT load during runs)**: [errata-archive.md](references/errata-archive.md)

---

## Recency Anchor (Before Declaring Done)

Before declaring a BMP Persian book edition ready, confirm all six:
1. `run_all_gates.py --project-root "<book-dir>" -v` passed with **`ALL-GATES RESULT: PASS`**.
2. Every chapter was audited **both** bilingually (EN vs. FA) **and** cold monolingually (FA without EN) across parallel slices, with settled passages selectively frozen.
3. Every refined rule/term was swept across 100% of chapters, Glossary, Endnotes, Notes, Bibliography, Credits, and Index—zero spot-fix drift.
4. `Print Interior.pdf` ran through `repair_typst_pdf_text_layer`, has `0` `Libertinus Serif` fallbacks, and passed `pdftoppm` visual PNG inspection.
5. `Publication Readiness Audit.md`, `Error Register.csv`, `HANDOFF.md`, and the candid Editorial Report (with "Nagging Doubts") are all updated.
6. Final `SHA256SUMS.txt` verifies 100% OK with zero stale scratch files.
