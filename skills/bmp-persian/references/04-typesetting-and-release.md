# Phase 5: Typesetting, Print/Digital Build Parity & Release Verification

Load this sheet **only during Phase 5 (Build & Release)** after all linguistic, adversarial, and visual-diff checks are frozen. Never edit `Editorial Archive/Chapter Drafts/*.md` without immediately re-running the deterministic build pipeline in the same turn.

---

## 1. Source-Aware Paragraph Stitching & Display Block Rules

In `build_*.py` (`stitch_prose_paragraphs`):
1. **Check English source terminal punctuation (`EN_TERM_RE`)**: Persian SOV clauses often end with `.` at the bottom of a source PDF page while the English paragraph continues onto the next page (`not EN_TERM_RE.search(en_cur)`). Always check English terminal punctuation **alongside** open-quote (`count("«") > count("»")`) and open-paren (`count("(") > count(")")`) checks across both `prose` and `dialogue` blocks.
2. **Mid-sentence `—` continuations vs. section breaks & epigraphs**:
   - Stitch blocks starting with `—` when the preceding prose block lacks terminal punctuation or has an odd em-dash count (`count("—") % 2 == 1`).
   - Never glue `—`-prefixed attributions (`— نامِ نویسنده`) onto preceding epigraphs.
   - Render standalone `—` section dividers centered (`#v(0.85em)#align(center)[—]#v(0.85em)`), never first-line indented.
3. **Paratext & drop-cap hygiene**:
   - Stitch PDF-justification single-word splits, detached `نگاه کنید به ...` (`see ...`) Index cross-references, wrapped multi-line Illustration Credits, and Index preambles (`hanging-indent: 0pt` on preamble, `1.5em` on entries).
   - Normalize `ZWNJ` (`\u200c`) and ezafe diacritics when deduplicating repeated chapter/section headings (`سپاس‌گزاری` vs. `سپاسگزاری`).
   - Skip isolated source PDF drop-cap letters (`'I'`), exclude publisher promo trailers/blank-foreword stubs from compiled outputs while keeping 1:1 blocks in `Editorial Archive/`.
4. **Display blocks, figures/captions & generous gestalt breathing room**:
   - **Block quotes & display units**: Distinctly style indented block quotes (`11.0pt`, `above: 2.05em, below: 2.15em`, `inset: (right: 2.0em, left: 1.6em)`, internal `leading: 1.34em, spacing: 1.50em`), verse stanzas (`above: 2.0em`, `below: 0.65em` before `verse_attr` else `2.05em`), speaker-turn dialogues/montages/SMS (`1.95em` outer clearance, `0.95–1.10em` between consecutive turns), and centered `—` / `* * *` dividers (`above: 1.85em, below: 1.85em`).
   - **Gestalt Figure + Caption Law (CRITICAL)**: Never write bare `#image(...)` + `#v(6pt)` + `#text(...)[caption]` inside a block with small `below` (Typst's `par.spacing = 1.72em` pushes the caption away from its photo while gluing it onto the prose below!). Always wrap `#image(...)` in `#block(above: 0pt, below: 0.65em)[...]`, style the caption (`9.6pt, fill: luma(50)`, `#pad(x: 1.8em)`), and set outer **`above: 1.45em, below: 2.35em`** (DOCX caption `w:after="420"`, EPUB `figure { margin: 1.6em auto 2.2em auto; }`).
   - **Opener headers & center-indent reset**: Always suppress running headers on front-matter and `heading.where(level: 1)` chapter-opening pages, add `costs: (widow: 1000%, orphan: 1000%)`, and add `#show align.where(alignment: center): set par(justify: false, first-line-indent: 0pt)` so `all: true` first-line indent never shifts centered headings, dividers, or captions off-center. Enforced deterministically by Gate 9 in `verify_release.py`.
5. **Unified column margins**: Never wrap multiline body/apparatus paragraphs in `#block(inset: ...)` or `#grid(...)` wrappers that shrink margins across page breaks.

---

## 2. Typst Print Interior (`6 × 9 in` RTL) & BiDi Safety

- **Geometry & fonts**: `6 × 9 in` (`432 × 648 pts`), `dir: rtl`, `lang: "fa"`, `binding: right`, margins Top `0.95in`, Bottom `1.0in`, Inside `0.95in`, Outside `0.85in`; `#set par(justify: true, leading: 1.38em, spacing: 1.72em, first-line-indent: (amount: 1.5em, all: true))` (never `spacing == leading` — Persian ascenders/descenders and ezafe kasras require airy line and paragraph breathing room).
- **Self-contained house font stack (`0` `Libertinus Serif` / OS fallbacks)**: Always pass `--font-path "<project>/Editorial Archive/Source/Fonts"` with:
  - Body: `("Athelas Arabic", "Damascus", "Adobe Caslon Pro", "Times New Roman")` (`11.6–11.8pt`)
  - `#show strong`: include `"Adobe Caslon Pro", "Times New Roman"` in the font array (with `0.25pt` synthetic stroke on `Athelas Arabic` or `Damascus` Bold) so bold Latin spans never fall back to `Libertinus Serif`.
  - Underlined titles: `#btitle[...]` (`offset: 2.2pt`) and `#ebtitle[...]` (`offset: 1.6pt`, restricted strictly to verified book/periodical titles, never bare author names or possessives).
- **BiDi macros & escaping**:
  - `#let en(body) = text(dir: ltr, lang: "en", font: ("Adobe Caslon Pro", "Times New Roman"))[#body\u{200E}] + "\u{200F}"` (inner `\u{200E}` prevents trailing `)` mirroring to `(`).
  - Never wrap Persian strings (`[صفحهٔ ۱]`) inside `#en[...]` or LTR blocks.
  - Escape literal `@` handles as `\@`, escape Chicago square brackets inside `#en[...]` as `\[...\]`, and unescape both in `strip_typst_macros` for DOCX/EPUB/Companion.
  - Terminate inline Typst footnotes with `;` (`#footnote[...];`), prepend `\u{2060}` before inline em-dashes, anchor caption trailing years with `\u{00A0}\u{200F}`, and wrap short (`<= 55` char) `#en[...]` parens in `#box[(...)]\u{200F}`.
  - Never wrap long (`> 55` char) Latin titles inside RTL parentheses across line breaks; format Glossary entries **Persian-first** with colon-introduced Latin (`: #en[...]`), `justify: false`, `hanging-indent: 1.2em`.
  - Render **Bilingual Selected Bibliography** as an RTL Persian paragraph followed by an indented LTR English sub-block (`above: 0.85em` clearance below Persian descenders/kasras, `Adobe Caslon Pro 9.2pt`), never as 100+ bottom-of-page footnotes. Note: in Typst, `dir: ltr` belongs on `#text(...)`, never `#block(...)`.
  - **TOC & Front Matter**: Cite the exact published source edition (never mislabel a published digital edition `ARC PDF`), never leave an empty front-matter stub page, and place multi-part chapter subtitles (`نامِ شخصیت — کشورها`) on a dedicated second line beneath chapter headings in `فهرستِ مطالب`. Never cram `فهرستِ مطالب` onto one page with tight margins (`0.72in`), `leading < 1.15em`, or `block(above: 0.34em, below: 0.42em)`: use standard page margins (`0.95in`/`1.0in`), `leading: 1.15em`, `row-gutter: 5.5pt`, and `block(above: 0.82em, below: 0.92em)` so TOC entries and subtitles breathe across 2 pages if needed. Give Glossary, Bibliography, and Index entries `leading >= 1.25em` and `spacing >= 1.45em`.
  - **Index pagination remapping**: When remapping source Hardcover Index numbers onto final Persian folios, run converged multi-pass `typst eval --font-path ... query(<hc>)` (exact same `--font-path` as `typst compile`), expand elided ranges (`۳۳۳–۴۱` → `۳۳۳–۳۴۱`) without altering dates, and keep `16_INDEX_Persian.md` aligned 1:1 in `Editorial Archive/`.

---

## 3. Mandatory Typst Selectable PDF Text-Layer Repair

Typst `0.15.x` shapes Arabic/Persian base+mark clusters (`نِ`, `دِّ`, `هٔ`) by emitting full clusters on both base glyphs (`w > 0`) and zero-width marks (`w == 0`) alongside multi-char `/ToUnicode` inside `/ReversedChars BMC`, corrupting `pdftotext` and copy-paste (`ضِّدِّد`, `خاِکِک`, `برسالو`, `کتابه‌ا`).

**Immediately after every `typst compile`**:
1. Run `repair_typst_pdf_text_layer(pdf_path)` (mapping `w == 0` mark GIDs to `<>`, clearing single-glyph mark `/ActualText` outside `/ReversedChars`, and reversing multi-char Arabic `/ToUnicode` & `/ActualText` codepoints inside `/ReversedChars`, updating binary `/Length` accurately).
2. Verify with `qpdf --check`, `pdffonts` (`0` `Libertinus Serif`/OS fallbacks), `pdfinfo` (`432 × 648 pts`), `pdftotext -bbox-layout` (`0` OOB words), and a `pdftotext` spot-check (`0` duplicated diacritics or reversed clusters).

---

## 4. Digital Parity (`Clean.docx`, `eBook.epub`, `Companion.md`) & Attribution

1. **Table-Free Apparatus & Zero Macro Leaks**: Convert Markdown pipe tables (`|`) in Glossaries/Apparatus to bullet items (`convert_md_tables_to_bullets`), parse nested bold/underline/italic spans recursively (`parse_inline_spans`), and strip all Typst/pipeline macros (`#en[...]`, `#btitle[...]`, `#ebtitle[...]`, `{{FN_FA:...}}`, `[BLOCK_ID]`) so `Clean.docx`, `eBook.epub`, and `Companion.md` have `0` raw `|`, `<u>`, or `*` leaks.
2. **Native OpenXML `Clean.docx`**:
   - Emit `word/styles.xml` (`Heading1`–`Heading3`, `TOCHeading` with `w:outlineLvl`), `word/settings.xml` (`<w:updateFields w:val="true"/>`), bookmarked headings, and an automatic RTL Word TOC (`<w:sdt>`).
   - Emit genuine `word/footnotes.xml` (`<w:footnoteReference w:id="..."/>`, `<w:bidi/>`, `<w:jc w:val="right"/>`, localized Persian superscript digits `۱، ۲، ۳...`, `fn_refs == fn_defs`).
   - Enforce `<w:ind w:firstLine="360"/>` on body paragraphs, explicit `<w:rtl/>` on FA runs and `<w:rtl w:val="0"/>` on split Latin runs, `0` `<w:jc w:val="left"/>` on Persian paragraphs, synced Publisher's Note, and all archival plates embedded in `word/media/` (`media == drawings`).
3. **Valid RTL EPUB 3 (`eBook.epub`) — Strict Package Contract (Enforced by `verify_release.py`)**:
   - **Mandatory OPF namespace**: `<package xmlns="http://www.idpf.org/2007/opf" version="3.0" ...>` — NEVER `http://www.idpf.org/opf` (missing `/2007` silently passes naive `ET.fromstring` while causing Apple Books, Calibre, Kindle, and Thorium to reject the EPUB as broken!).
   - **Uncompressed `mimetype` first (`ZIP_STORED`)**, valid `META-INF/container.xml` pointing to the OPF, 1:1 manifest ↔ archive and spine ↔ manifest parity, backward-compatible `toc.ncx` (`<spine toc="ncx" page-progression-direction="rtl">`), nested `nav.xhtml` (`properties="nav"`, NO `<strong>` inside `<a>`) plus `<nav epub:type="landmarks">`, and embedded house Persian/English fonts (`Athelas Arabic`, `Adobe Caslon Pro`) with `@font-face` + `META-INF/com.apple.ibooks.display-options.xml` (`specified-fonts=true`) and `epub:type="noteref"` / `epub:type="footnote"`.
   - Always incorporate the front cover (cropped to exact trim) when available, sized and compressed for crisp e-reader display without bloating file size (`1200–1600 px` wide, JPEG `82–85%`, typically `~300–650 KB` rather than multi-megabyte print PNGs); explicit `dir="rtl"` and `page-progression-direction="rtl"`; strip `</?u>` from `<h1..h3>` and `nav.xhtml`; dynamic UTC `dcterms:modified`; all plates embedded in `OEBPS/images/` (`imgs == figs == opf_imgs`).
4. **Author vs. Translator Attribution, Persian Imprint Name & Cover Protection**:
   - Credit the book's **author** (Persian + English) on Cover, Spine, Half-Title/Title, Colophon, odd running heads, and EPUB `<dc:creator>`. Omit translator and cover-designer personal names per BMP policy unless the author explicitly directs otherwise for that title.
   - **Persian imprint & stamp (`هیولایِ خوش‌خیم`, NO `نشرِ`)**: Always write **`هیولایِ خوش‌خیم`** (never `نشرِ هیولایِ خوش‌خیم`) in Persian colophons, forewords, metadata, `<dc:publisher>`, and stamps (`برگردانِ فارسی و دستگاهِ انتقادی از هیولایِ خوش‌خیم`), echoing that *هیولایِ خوش‌خیم* is both publisher and translator. Use the canonical stamp asset `BMP Assets/Brand & Logos/Benign Monster Press - Persian Name and Black Octopus.png` (already updated without `نشرِ`).
   - Never merge single-page front/back covers onto `Print Interior.pdf` (shifts recto/verso parity).
   - Never allow `build_*.py` to overwrite an approved `Publication/Cover Artwork/` package (`Cover Proof.pdf`, `Front Cover.png`, `Read Me.md`, or multi-file `SHA256SUMS.txt`).

---

## 5. Final Release Gate, Visual PNG Inspection & Handoff

1. Run the unified hard all-gates script (strict by default):
   ```bash
   python3 bmp-master-translation/scripts/run_all_gates.py --project-root "<project-dir>" -v
   ```
   Confirm: **Gate 1 + 1B** (Local + Universal `audit_persian.py --strict --fail-on-warn`) = `0` violations; **Freeze Guard + Two-Brain Review Gate (`verify-reviews`)** = `PASS`; **Gate 2 (Hard AI-Slop Scan)** = `0` flagged files; **Gate 3 (Release Gate)** = `PASS` (fonts, `qpdf`, `0` `Libertinus`, DOCX XML, EPUB XML, page-count parity across `Print Interior.pdf`, `Printing Instructions.md`, `Publication/Read Me.md`, and `CURRENT_MANUSCRIPT.json`, and `100%` `SHA256SUMS.txt` OK).
2. Generate a crisp mobile/WhatsApp reading copy (`- Small.pdf`, ~5–8 MB) automatically whenever `Print Interior.pdf` exceeds `15 MB`, leaving 100% of vector text and publisher logos untouched and compressing only large lossless photographs:
   ```bash
   python3 bmp-master-translation/scripts/chapter_orchestrator.py compress-pdf --in "<Print Interior.pdf>" --out "<Small.pdf>"
   ```
3. Render `150–200 DPI` PNGs (`pdftoppm -png -r 150` or Apple `PDFKit`) of front matter, TOC, body pages with bottom-of-page footnotes, block quotes/verse/SMS, Glossary, Critical Endnotes, Selected Bibliography, and remapped Index, and visually inspect them via `read_file`.
4. Update `Publication Readiness Audit.md` (separating editorial, Persian export integrity, print, and Iran Art. 22 vs. Berne copyright findings), `Error Register.csv`, `HANDOFF.md`, `~/Desktop/<Book> — Report.md`, and `~/Desktop/<Book> — a noob's guide.md`.
