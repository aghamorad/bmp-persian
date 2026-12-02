# English-to-Persian Translation Skill

An open-source, tool-neutral **English-to-Persian Translation Skill** (and companion writing, RTL typesetting, UI design, and accessibility skills) for AI agents including Claude Code, Codex, Gemini/Antigravity, OpenCode, Cursor, and Hermes.

Built to eliminate stiff "translationese" (`بویِ ترجمه`), broken English word order, and mangled right-to-left (`RTL`) typography — and bundled with companion skills for clean book publishing, de-AI prose editing, anti-slop UI design, and senior-friendly ergonomics.

## Included Skills

1. **`persian-translation`** — Publication-grade English-to-Persian translation combining source fidelity, sentence-boundary reconfiguration, strict **SOV** (*Subject–Object–Verb*) clause architecture, seven EN→FA morphosyntactic rules, bottom-of-page footnote relocation for unfamiliar acronyms, and **RTL/BiDi typesetting rules** for Typst, Word (`.docx`), and EPUB 3.
2. **`natural-persian-prose`** — Idiomatic, calque-free Persian writing and editing, complete with `scripts/audit_persian.py` (a zero-dependency linter checking Unicode purity, Persian punctuation, ZWNJ half-spaces, calques, and syntax slips).
3. **`book-production`** — Print-ready PDF (Typst) and reflowable EPUB 3 (`pandoc`) book builder supporting **both Persian/RTL and English/LTR** (`binding: right`, Persian folio & footnote numerals, BiDi `#en(...)` wrapper, right-to-left EPUB progression).
4. **`avoid-ai-writing`** — Bilingual English + Persian structural AI-slop auditor and rewriter (`scripts/scan_slop.py`, `detector/`), preserving human sentence spines and scholarly/literary cadence.
5. **`anti-slop-design`** — Art direction, layout geometry, edge-case hardening (`break-ui`), mobile touch rules, and `scripts/scan_ui_slop.py`.
6. **`grandparent-ergonomics`** — **The 75-Year-Old Rule**: zero-configuration first launch, `>= 44pt` touch targets, jargon-free Persian/English UX, cursor-aware half-space (`\u200c`) typing ergonomics, 1-tap paste & connection verification, and 1-click self-updates.

---

## Quick Install

### Option 1: Install across detected AI agent stores
```bash
git clone https://github.com/aghamorad/english-to-persian-translation-skill.git
cd english-to-persian-translation-skill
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
# 1. Audit Persian prose or translations for calques, script leaks, ZWNJ, and syntax traps
python3 skills/natural-persian-prose/scripts/audit_persian.py path/to/persian.md --strict

# 2. Scan English or Persian prose for structural AI-slop patterns
python3 skills/avoid-ai-writing/scripts/scan_slop.py path/to/draft.md --lang auto --context academic

# 3. Scan a UI codebase for generic AI-template slop
python3 skills/anti-slop-design/scripts/scan_ui_slop.py path/to/app-src

# 4. Build an RTL Persian (or LTR English) print PDF + EPUB 3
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

- Curated and authored by **Morad Moazami** ([`@aghamorad`](https://github.com/aghamorad)).
- `skills/avoid-ai-writing` incorporates and adapts MIT-licensed work recorded in `skills/avoid-ai-writing/UPSTREAM.json` and `skills/avoid-ai-writing/LICENSE`.
- Released under the [MIT License](LICENSE).
