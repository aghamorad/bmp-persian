# Phase 1: Setup, Block Inventory, `book_profile.json` & Master Glossary Lock

Load this sheet **only during Phase 1 (Setup)** before drafting begins.

---

## 1. Canonical Project Layout

Organize every BMP Persian book project with plain Title Case folders under your books workspace (`<books-dir>/<Book>/`):
- `Editorial Archive/Source/Tagged Source Blocks/` — 100% extracted source blocks (`*_Tagged.txt`)
- `Editorial Archive/Source/Extracted Images/` — plates, charts, facsimiles, crop ledger
- `Editorial Archive/Source/Fonts/` — self-contained book fonts (`Athelas Arabic` or `Amiri`/`Noto Naskh Arabic`, `Damascus`, `Adobe Caslon Pro` or `EB Garamond`)
- `Editorial Archive/Chapter Drafts/` — 1:1 aligned Persian drafts (`*_Persian.md`)
- `Editorial Archive/Introduction and Notes/` — `Master Glossary.md`, `Translator Critical Endnotes.md`
- `Editorial Archive/Production/` — `book_profile.json`, `audit_chapters.py`, `build_*.py`, `Source Alignment.csv`, `Error Register.csv`
- `Publication/` — `Print Production/` (`Print Interior.pdf`, `Printing Instructions.md`), `Digital Edition/` (`Clean.docx`, `Ebook.epub`, `Companion.md`), `Cover Artwork/`, `Read Me.md`, `SHA256SUMS.txt`
- `CURRENT_MANUSCRIPT.json`, `HANDOFF.md`

---

## 2. 100% Block Extraction & OCR Completeness

1. Inventory **100%** of geometric/logical source blocks (`[SECTION_XX_PDFYYY_PZZZ]`) across **every** section: front matter, dedication, epigraphs, chapters, captions, plates, acknowledgments, author endnotes, bibliography, illustration credits, index, and about-the-author.
2. Never exempt front or back matter from translation or automated gates. Exclude publisher newsletter promos and duplicate trailing nav bars only during **Phase 5 compilation**, while preserving 1:1 block alignment in `Editorial Archive/`.
3. **Scan & Illustrated-Page Check**: Inventory pages with empty or unusually short extracted text, and visually inspect illustrated pages (including text beneath figures) and sample raster pages when plain `*_Tagged.txt` drops italic titles or ellipses (`…`). Matching existing block IDs does not prove OCR did not skip a paragraph.
4. Bundle required fonts in `Editorial Archive/Source/Fonts/` immediately so builds never depend on host font state.

---

## 3. Create `Editorial Archive/Production/book_profile.json`

Every project declares its structure in `book_profile.json` so `audit_chapters_template.py` stays 100% book-agnostic with zero hardcoded past-book assumptions:

```json
{
  "book_title_en": "Original Title",
  "book_title_fa": "عنوانِ فارسی",
  "author_en": "Author Name",
  "author_fa": "نامِ نویسنده",
  "genre": "nonfiction",
  "calendar_policy": "gregorian_lock",
  "zwnj_policy": "standard_bmp",
  "kasreh_policy": "athelas_print",
  "prose_slug_patterns": ["^00_INTRO", "^\\d+_CH\\d+", "^\\d+_PROLOGUE", "^\\d+_EPILOGUE", "^\\d+_ACK"],
  "non_prose_slugs": ["00_FRONT_MATTER", "14_BIBLIOGRAPHY", "15_ILLUSTRATION_CREDITS", "16_INDEX", "29_NOTES"],
  "has_index": true,
  "has_plates": false,
  "has_bilingual_bibliography": true,
  "proper_noun_drift_patterns": [
    {"label": "example_name_drift", "pattern": "عبدل\\s+حمید", "suggestion": "عبدالحمید"}
  ],
  "allow_exceptions": [
    {"block_id": "01_CH01_PDF012_P004", "rule": "dash_parity", "reason": "Verified Tier-1 authorial quirk"}
  ]
}
```

- Set `"genre": "fiction"` and `"calendar_policy": "contextual_shamsi"` **only** when translating Iranian-context contemporary fiction where Solar Hijri dates are explicitly requested for Iran-situated events (keeping Gregorian dates for Western settings/pop culture). For all scholarly/historical nonfiction and Western fiction, keep `"calendar_policy": "gregorian_lock"`.
- Populate `proper_noun_drift_patterns` directly from `Master Glossary.md` before Phase 2, and update it immediately whenever a name/title is refined book-wide.

---

## 4. Lock `Master Glossary.md` (Contextual Decision Glossary)

Lock every recurring person, character, place, street, institution, agency, historical event, book/periodical title, and key concept **before** drafting chapters.

- **Contextual rules, not blind find-replace**: Record when a term is a codename vs. ordinary noun, which socio-stylistic register an idiom carries, and any deliberate narrator substitutions.
- **Iranian Persian standard forms**: Always use established Iranian forms (`کاگ‌ب` for KGB, `گِ‌رِ‌او` for GRU, `اِن‌کاوه‌ده` for NKVD, `ام‌آی۶`, `ام‌آی۵`, `سیا`, `اف‌بی‌آی`, `بی‌بی‌سی`, `ب‌ام‌و` for BMW, `ددت` for DDT, `آشویتس`, `ورشو`, `پرووانس`, `ژان-پُل سارتر`, `لئون بْلوم`)—never English letter-names (`کی‌جی‌بی`, `بی‌ام‌و`) or dotted phonetic soup (`دِ.دِ.تِ`, `پ.س.دو.ب`).
- **Homograph vocalization**: Vocalize ambiguous names on sight (`پُل` for *Paul* and *Pohl* so neither reads as "bridge").
- **Persian-first format (BiDi-safe)**: Format Glossary entries **Persian-first** with colon-introduced long (`> 55` char) Latin titles (`: #en[...]`), never wrapping multi-line `(#en[...])` parens or `→` arrows, and never leaving raw Markdown pipe tables (`|`), raw `[BLOCK_ID]` tags, or leaked `#en[...]` macros in reader-facing exports.
- **Zero-Spot-Fix Synchronization**: Whenever a term, name, or book title (`<u>*...*</u>`) is refined anywhere, sweep it verbatim across **all** chapters, `Master Glossary.md`, `Translator Critical Endnotes.md`, Notes, Bibliography, Illustration Credits, and Index in the same turn, and add a regression pattern to `book_profile.json`.

---

## 5. Resolved Two-Channel Note Architecture (Zero Ambiguity)

BMP uses **strictly two** translator note channels (never inline parenthetical glosses in body prose):

| Channel | Syntax / Location | Exact Scope | Placement Rule |
| :--- | :--- | :--- | :--- |
| **1. Brief Bottom-of-Page Note** | `{{FN_FA:...}}` (rendered as RTL bottom-of-page footnote) | Unfamiliar foreign acronyms (`SIS`, `GCHQ`, `DFLP`, `ANC`, `BDS`), original-language terms/titles (`Podstava`, `Nelegaly`), brief wordplay notes, or concise factual/calendar flags. | **Anchor-Level Placement**: Attach immediately after the exact word, title, or quote it annotates—**even inside a block ending mid-sentence at a PDF page turn**. Never push it onto the next page's block. Never place at index `0`, never split an ezafe (`ِ{{FN_FA:`), always open with an RTL Persian prefix (`در متنِ اصلی: ` / `عنوانِ اصلی: `), and never end with `#en[...].` (causes `.Word` BiDi dot reversal). |
| **2. Critical Endnotes** | `Translator Critical Endnotes.md` (`یادداشت‌هایِ مترجم`, independent counter `۱`–`N`) | Substantive historical context, source criticism, archival cross-references, edition genealogy, or extended corrections of source anomalies. | Strictly label external historical background (`خارج از متنِ [نویسنده]`) separately from what the author prints. Verify every historical date, name, rank, and algorithmic Solar Hijri conversion (`g2j`/`j2g`) against primary sources—never invent motives or unverified biographies. |

- **Authorial notes**: Preserve original author footnotes/endnotes in full; in nonfiction where authorial chapter notes appear in both `NOTES` and bottom-of-page `endnotes_fa.json` (`#en-fn`), translate 100% of both layers into glossary-locked RTL Persian.
- **Redundant English-reader glosses**: If the English source glosses a Persian word for English readers (e.g., `Azadi (Freedom) Square`), drop the redundant gloss cleanly; if an entire block is solely a dictionary gloss for English readers, mark it `[GLOSS_OMITTED]` in the tagged draft rather than inventing filler.
