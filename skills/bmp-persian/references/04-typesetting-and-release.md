# Phase 5: Typesetting, Print/Digital Build Parity & Release Verification

Load this sheet **only during Phase 5 (Build & Release)** after all linguistic, adversarial, and selective-freeze checks are complete. Never edit `Editorial Archive/Chapter Drafts/*.md` without immediately re-running the deterministic build pipeline in the same turn.

---

## 1. Source-Aware Paragraph Stitching & Display Block Rules

In `build_*.py` (`stitch_prose_paragraphs`):
1. **Check English source terminal punctuation (`EN_TERM_RE`)**: Persian SOV clauses often end with `.` at the bottom of a source PDF page while the English paragraph continues onto the next page (`not EN_TERM_RE.search(en_cur)`). Always check English terminal punctuation **alongside** open-quote (`count("«") > count("»")`) and open-paren (`count("(") > count(")")`) checks across both `prose` and `dialogue` blocks.
2. **Mid-sentence `—` continuations vs. section breaks & epigraphs**:
   - Stitch blocks starting with `—` when the preceding prose block lacks terminal punctuation or has an odd em-dash count (`count("—") % 2 == 1`).
   - Never glue `—`-prefixed attributions (`— نامِ نویسنده`) onto preceding epigraphs.
   - Render standalone `—` section dividers centered (`#v(0.3em)#align(center)[—]#v(0.3em)`), never first-line indented.
3. **Paratext & drop-cap hygiene**:
   - Stitch PDF-justification single-word splits, detached `نگاه کنید به ...` (`see ...`) Index cross-references, wrapped multi-line Illustration Credits, and Index preambles (`hanging-indent: 0pt` on preamble, `1.5em` on entries).
   - Normalize `ZWNJ` (`\u200c`) and ezafe diacritics when deduplicating repeated chapter/section headings (`سپاس‌گزاری` vs. `سپاسگزاری`).
   - Skip isolated source PDF drop-cap letters (`'I'`), exclude publisher promo trailers/blank-foreword stubs from compiled outputs while keeping 1:1 blocks in `Editorial Archive/`.
4. **Display blocks**: Distinctly style indented block quotes (`10.9pt`), verse stanzas, speaker-turn dialogues, display ad headlines, slideshow montages, and stitched multi-line SMS bubbles across Typst, DOCX, and EPUB.
5. **Unified column margins**: Never wrap multiline body/apparatus paragraphs in `#block(inset: ...)` or `#grid(...)` wrappers that shrink margins across page breaks.

---

## 2. Typst Print Interior (`6 × 9 in` RTL) & BiDi Safety

- **Geometry & fonts**: `6 × 9 in` (`432 × 648 pts`), `dir: rtl`, `lang: "fa"`, `binding: right`, margins Top `0.95in`, Bottom `1.0in`, Inside `0.95in`, Outside `0.85in`; `first-line-indent: (amount: 1.5em, all: true)`.
- **Self-contained house font stack (`0` `Libertinus Serif` / OS fallbacks)**: Always pass `--font-path "<project>/Editorial Archive/Source/Fonts"` with:
  - Body: `("Athelas Arabic", "Amiri", "Noto Naskh Arabic", "Damascus", "Adobe Caslon Pro", "EB Garamond", "Times New Roman")` (`11.6–11.8pt`)
  - `#show strong`: include `"Adobe Caslon Pro", "EB Garamond", "Times New Roman"` in the font array (with `0.25pt` synthetic stroke on `Athelas Arabic` or native bold weights) so bold Latin spans never fall back to `Libertinus Serif`.
  - Underlined titles: `#btitle[...]` (`offset: 2.2pt`) and `#ebtitle[...]` (`offset: 1.6pt`, restricted strictly to verified book/periodical titles, never bare author names or possessives).
- **BiDi macros & escaping**:
  - `#let en(body) = text(dir: ltr, lang: "en", font: ("Adobe Caslon Pro", "EB Garamond", "Times New Roman"))[#body\u{200E}] + "\u{200F}"` (inner `\u{200E}` prevents trailing `)` mirroring to `(`).
  - Never wrap Persian strings (`[صفحهٔ ۱]`) inside `#en[...]` or LTR blocks.
  - Escape literal `@` handles as `\@`, escape Chicago square brackets inside `#en[...]` as `\[...\]`, and unescape both in `strip_typst_macros` for DOCX/EPUB/Companion.
  - Terminate inline Typst footnotes with `;` (`#footnote[...];`), prepend `\u{2060}` before inline em-dashes, anchor caption trailing years with `\u{00A0}\u{200F}`, and wrap short (`<= 55` char) `#en[...]` parens in `#box[(...)]\u{200F}`.
  - Never wrap long (`> 55` char) Latin titles inside RTL parentheses across line breaks; format Glossary entries **Persian-first** with colon-introduced Latin (`: #en[...]`), `justify: false`, `hanging-indent: 1.2em`.
  - Render **Bilingual Selected Bibliography** as an RTL Persian paragraph followed by an indented LTR English sub-block (`above: 0.85em` clearance below Persian descenders/kasras, `9.2pt` Latin serif), never as 100+ bottom-of-page footnotes. Note: in Typst, `dir: ltr` belongs on `#text(...)`, never `#block(...)`.
  - **TOC & Front Matter**: Cite the exact published source edition, never leave an empty front-matter stub page, and place multi-part chapter subtitles (`نامِ شخصیت — کشورها`) on a dedicated second line beneath chapter headings in `فهرستِ مطالب`.
  - **Index pagination remapping**: When remapping source Hardcover Index numbers onto final Persian folios, run converged multi-pass `typst eval --font-path ... query(<hc>)` (exact same `--font-path` as `typst compile`), expand elided ranges (`۳۳۳–۴۱` → `۳۳۳–۳۴۱`) without altering dates, and keep `16_INDEX_Persian.md` aligned 1:1 in `Editorial Archive/`.

---

## 3. Mandatory Typst Selectable PDF Text-Layer Repair

Typst `0.15.x` shapes Arabic/Persian base+mark clusters (`نِ`, `دِّ`, `هٔ`) by emitting full clusters on both base glyphs (`w > 0`) and zero-width marks (`w == 0`) alongside multi-char `/ToUnicode` inside `/ReversedChars BMC`, corrupting `pdftotext` and copy-paste (`ضِّدِّد`, `خاِکِک`, `برسالو`, `کتابه‌ا`).

**Immediately after every `typst compile`**:
1. Run `repair_typst_pdf_text_layer(pdf_path)` (mapping `w == 0` mark GIDs to `<>`, clearing single-glyph mark `/ActualText` outside `/ReversedChars`, and reversing multi-char Arabic `/ToUnicode` & `/ActualText` codepoints inside `/ReversedChars`, updating binary `/Length` accurately).
2. Verify with `qpdf --check`, `pdffonts` (`0` `Libertinus Serif`/OS fallbacks), `pdfinfo` (`432 × 648 pts`), `pdftotext -bbox-layout` (`0` OOB words), and a `pdftotext` spot-check (`0` duplicated diacritics or reversed clusters).

---

## 4. Digital Parity (`Clean.docx`, `Ebook.epub`, `Companion.md`) & Attribution

1. **Table-Free Apparatus & Zero Macro Leaks**: Convert Markdown pipe tables (`|`) in Glossaries/Apparatus to bullet items (`convert_md_tables_to_bullets`), parse nested bold/underline/italic spans recursively (`parse_inline_spans`), and strip all Typst/pipeline macros (`#en[...]`, `#btitle[...]`, `#ebtitle[...]`, `{{FN_FA:...}}`, `[BLOCK_ID]`) so `Clean.docx`, `Ebook.epub`, and `Companion.md` have `0` raw `|`, `<u>`, or `*` leaks.
2. **Native OpenXML `Clean.docx`**:
   - Emit `word/styles.xml` (`Heading1`–`Heading3`, `TOCHeading` with `w:outlineLvl`), `word/settings.xml` (`<w:updateFields w:val="true"/>`), bookmarked headings, and an automatic RTL Word TOC (`<w:sdt>`).
   - Emit genuine `word/footnotes.xml` (`<w:footnoteReference w:id="..."/>`, `<w:bidi/>`, `<w:jc w:val="right"/>`, localized Persian superscript digits `۱، ۲، ۳...`, `fn_refs == fn_defs`).
   - Enforce `<w:ind w:firstLine="360"/>` on body paragraphs, explicit `<w:rtl/>` on FA runs and `<w:rtl w:val="0"/>` on split Latin runs, `0` `<w:jc w:val="left"/>` on Persian paragraphs, synced Publisher's Note, and all archival plates embedded in `word/media/` (`media == drawings`).
3. **Valid RTL EPUB 3 (`Ebook.epub`)**:
   - Uncompressed `mimetype` first; explicit `dir="rtl"` and `page-progression-direction="rtl"` on `<spine>` (HTML `dir` attributes, never CSS `direction`/`unicode-bidi`); strip `</?u>` from `<h1..h3>` and `nav.xhtml`; dynamic UTC `dcterms:modified`; all plates embedded in `OEBPS/images/` (`imgs == figs == opf_imgs`).
4. **Author Attribution & Cover Protection**:
   - Credit the book's **author** (Persian + English) on Cover, Spine, Half-Title/Title, Colophon, odd running heads, and EPUB `<dc:creator>`.
   - Never merge single-page front/back covers onto `Print Interior.pdf` (shifts recto/verso parity).
   - Never allow `build_*.py` to overwrite an approved `Publication/Cover Artwork/` package (`Cover Proof.pdf`, `Front Cover.png`, `Read Me.md`, or multi-file `SHA256SUMS.txt`).

---

## 5. Final Release Gate, Visual PNG Inspection & Handoff

1. Run the unified all-gates script:
   ```bash
   python3 skills/bmp-persian/scripts/run_all_gates.py --project-root "<project-dir>" -v
   ```
   Confirm: **Gate 1 (Manuscript + Syntax Audit)** = `0` hard violations; **Gate 2 (AI-Slop Scan)** reviewed/clean; **Gate 3 (Release Gate)** = `PASS` (fonts, `qpdf`, `0` `Libertinus`, DOCX XML, EPUB XML, page-count parity across `Print Interior.pdf`, `Printing Instructions.md`, `Publication/Read Me.md`, and `CURRENT_MANUSCRIPT.json`, and `100%` `SHA256SUMS.txt` OK).
2. Render `150–200 DPI` PNGs (`pdftoppm -png -r 150`) of front matter, TOC, body pages with bottom-of-page footnotes, block quotes/verse/SMS, Glossary, Critical Endnotes, Selected Bibliography, and remapped Index, and visually inspect them.
3. Update `Publication Readiness Audit.md` (separating editorial, Persian export integrity, print, and copyright findings), `Error Register.csv`, `HANDOFF.md`, and the Editorial Report.
