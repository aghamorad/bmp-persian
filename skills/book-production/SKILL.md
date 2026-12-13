---
name: book-production
description: This skill should be used when the user wants to "typeset a book", "make
  a print-ready PDF", "produce an EPUB", "lay out a manuscript", "set trim size and
  margins", "add running heads and page numbers", "control widows and orphans", or
  prepare a novel, literary nonfiction, or academic book for print. Covers Typst print
  typesetting, Pandoc EPUB conversion, and iterative PDF inspection.
---

# Book Production

Produce professional, print-ready books (novels, literary nonfiction, academic books) from Markdown manuscripts, using Typst for print PDF and Pandoc for EPUB. Preserve the manuscript's prose exactly.

## Invariable rule

Never alter manuscript prose. The Markdown sources in `manuscript/` are the author's work and are read-only. Only generated files under `build/` and the typesetting config `meta.typ` may be created or edited. If a layout problem could be fixed either by tweaking typesetting or by editing prose, fix it with typesetting — never by touching the manuscript. Do not normalize punctuation, casing, or line breaks in the manuscript. If prose-level editing is genuinely required, stop and ask.

## Toolchain

Two executables, both required and on PATH:

- `typst` ≥ 0.15 — typesetting engine
- `pandoc` ≥ 3.2 — Typst writer (`-t typst`) and EPUB writer (`-t epub3`)

Pandoc 2.x lacks the Typst writer; upgrade if `pandoc -t typst` is unrecognized.

## Workflow

1. Materialize the support files (below) once.
2. Set up the project: `manuscript/*.md` + `meta.typ`.
3. Build (`build.py`).
4. Inspect the rendered PDF and correct layout problems.
5. Iterate 3–4 until clean, then deliver.

## Project layout

```
project/
├── manuscript/
│   ├── front.md   — front matter (dedication, epigraph, preface, foreword)
│   ├── body.md    — the book body (chapters)                 [required]
│   └── back.md    — back matter (appendices, notes, index)
├── meta.typ       — editable typesetting + metadata config (see below)
├── epub/style.css — optional EPUB stylesheet (bundled fallback used otherwise)
└── build/         — generated; safe to delete
    ├── book.pdf
    └── book.epub
```

`manuscript/*.md` uses Pandoc Markdown: `#` / `##` headings, `> ` blockquotes, `- ` lists, `^[note]` or `[^id]` footnotes, `*italic*`, `**bold**`. Smart punctuation is enabled (`markdown+smart`), so straight quotes become curly quotes during conversion.

`front.md` and `back.md` are optional; `body.md` is required. If a single manuscript exists, name it `body.md`. Flat layout (`front.md`/`body.md`/`back.md` in the project root) is also accepted.

## Bundled Support Files (Pre-Materialized on Disk)

All starter build scripts and templates are already materialized inside `skills/book-production/` — copy them into a new book workspace (`cp -R skills/book-production/assets/* .` and `skills/book-production/scripts/build.py`) rather than rewriting from scratch:

- [scripts/build.py](scripts/build.py) — Deterministic Pandoc + Typst PDF + EPUB 3 builder (`--pdf`, `--epub`, metadata sync).
- [assets/typst/book.typ](assets/typst/book.typ) — Bilingual LTR/RTL (`en`/`fa`) print book template with recto chapter starts, suppressed opener headers, widow/orphan guards, centered-indent reset, and gestalt figure+caption clearance (`below: 2.35em`).
- [assets/typst/meta.example.typ](assets/typst/meta.example.typ) — Declarative trim, font, leading, margin, and RTL/LTR configuration sheet.
- [assets/epub/style.css](assets/epub/style.css) — Reflowable EPUB 3 stylesheet with RTL/LTR parity, airy blockquotes, and figure/caption separation.

## Config (meta.typ)

Copy `book-production/assets/typst/meta.example.typ` to the project root as `meta.typ`, then edit. It is the single source of truth for both print and EPUB metadata. The template reads these keys:

- Metadata: `book-title`, `book-subtitle`, `book-author`, `book-series`, `book-edition`, `book-year`, `book-publisher`, `book-isbn`, `book-lang` (`"en"`/`"fa"`), `book-dir` (`"ltr"`/`"rtl"`), `toc-title`
- Trim/margins: `trim-width`, `trim-height`, `margin-top`, `margin-bottom`, `margin-inside`, `margin-outside` (inside > outside for gutter)
- Typography: `body-font`, `heading-font`, `body-size`, `leading`, `first-line-indent`, `strong-stroke`, `justify`, `hyphenate`
- Widows/orphans: `widow-cost`, `orphan-cost`
- Chapters: `chapter-start-recto`, `chapter-drop`, `chapter-size`, `title-size`, `toc-depth`

## Build

From the project directory:

```
python3 book-production/scripts/build.py --project .
```

The script reads `manuscript/*.md` and `meta.typ`, then writes `build/book.pdf` (print) and `build/book.epub` (reflowable). It never writes to `manuscript/` or `meta.typ`. Flags: `--skip-pdf`, `--skip-epub`.

Internally it: (1) copies `meta.typ` into `build/`; (2) converts each fragment with `pandoc -f markdown+smart -t typst --wrap=none`; (3) copies `book.typ`; (4) runs `typst compile book.typ book.pdf`; (5) builds the EPUB with `pandoc -t epub3 --toc --css style.css` and metadata extracted from `meta.typ`.

The template handles automatically: trim size and mirrored margins; running heads (book title in small caps on verso, chapter title on recto, blind on chapter-openers and front matter); bottom-centered folios (blind on title pages, roman in front matter, arabic restarting at 1 in the body); chapter openings with a configurable drop; optional recto chapter starts; widow/orphan control; no-indent first paragraph after a heading; auto-generated Contents whose page numbers respect the roman→arabic restart; half-title/title/copyright pages from metadata.

## Inspect and correct (required before finishing)

Never deliver a PDF without inspecting the rendered result.

1. `pdfinfo build/book.pdf | grep Pages` — page count and blank-page sanity check.
2. `pdftotext -f N -l N build/book.pdf -` — per-page text; the last non-empty line is usually the folio, the first may be a running head or chapter title.
3. `pdftoppm -png -r 110 build/book.pdf build/png/page` — render pages and view them to judge chapter drop, head/folio position, and margins.
4. `pdftotext -f N -l N -bbox build/book.pdf -` — bounding boxes for precise checks: left text edge equals `margin-inside` on recto and `margin-outside` on verso; indented paragraphs start `margin + first-line-indent` further in; the folio x-centers near half the trim width.

If images cannot be viewed in the environment, rely on `pdftotext` and `-bbox` instead — they are sufficient to verify folios, running heads, indentation, and page breaks.

## Reference: typesetting values

Trim sizes (width × height): US trade 6×9 in (general nonfiction); digest 5.5×8.5 in (novels, literary fiction, memoirs); mass market 4.25×7 in; UK B-format 5.06×7.81 in; crown quarto 7.44×9.68 in; royal 6.14×9.21 in (academic monographs).

Margins: gutter (inside) must exceed fore-edge (outside). 6×9: top/bottom 0.85–1.0 in, inside 0.9–1.1 in, outside 0.65–0.75 in. 5.5×8.5: top/bottom 0.8–0.9 in, inside 0.85–1.0 in, outside 0.6–0.7 in. Keep top and bottom ≥ 0.8 in for the running head and folio.

Typography: body 10–11.5 pt (novels 10.5–11 pt; academic 10–10.5 pt); leading 1.35–1.5 em; first-line indent 1.25–1.5 em for indented style, 0 pt for block style; justify on, hyphenation on for justified text. Default body font for our books is `Athelas Arabic` (paired with `Damascus` Bold for headings and `#strong` weights, and `Adobe Caslon Pro` for Latin citations/footnotes; English editions use `EB Garamond`). Fonts must be installed where Typst runs — verify with `typst fonts`; `body-font`/`heading-font` must match an exact family name. If a specific font is required, install it first.

Running heads and folios: verso (even) = book title, recto (odd) = chapter title, both small caps; blind on chapter-openers and all front matter. Folios bottom-centered: blind on half-title/title/copyright, lowercase roman in front matter, arabic restarting at 1 in the body. The restart recipe is `#set page(numbering: "1")` followed by `#counter(page).update(1)` — `update(1)` makes the next page 1; `update(0)` would render "0", so never use 0.

Widow/orphan control lives on `text`, not `par`: `#set text(costs: (widow: 1000%, orphan: 1000%))`. The values are penalties (higher = stricter), not counts. `par(widows: 2)` does not exist in Typst.

Front/back matter order: half-title (recto), title page (recto), copyright (verso), dedication, epigraph, Contents, foreword/preface/introduction, body, appendix/notes/bibliography/index, acknowledgments. The template generates the first three plus Contents automatically; the rest go in `front.md` and `back.md`.

## Reference: genre presets

Copy the relevant block into `meta.typ`, replacing the example values. Anything omitted keeps the example default.

Novel (digest, generous leading, indented, recto chapter starts):

```typst
#let trim-width = 5.5in
#let trim-height = 8.5in
#let margin-top = 0.85in
#let margin-bottom = 0.85in
#let margin-inside = 0.9in
#let margin-outside = 0.65in
#let body-size = 10.5pt
#let leading = 1.4em
#let first-line-indent = 1.5em
#let chapter-start-recto = true
#let chapter-drop = 2.5in
#let chapter-size = 1.7em
```

Literary nonfiction (6×9, block or indented, modest drop):

```typst
#let trim-width = 6in
#let trim-height = 9in
#let margin-top = 0.9in
#let margin-bottom = 0.9in
#let margin-inside = 1.0in
#let margin-outside = 0.7in
#let body-size = 10.5pt
#let leading = 1.45em
#let first-line-indent = 0pt
#let chapter-start-recto = false
#let chapter-drop = 1.6in
#let chapter-size = 1.5em
```

Academic (royal trim, smaller body, deeper TOC):

```typst
#let trim-width = 6.14in
#let trim-height = 9.21in
#let margin-top = 0.95in
#let margin-bottom = 0.95in
#let margin-inside = 1.05in
#let margin-outside = 0.75in
#let body-size = 10pt
#let leading = 1.4em
#let first-line-indent = 1.4em
#let chapter-start-recto = true
#let chapter-drop = 1.5in
#let chapter-size = 1.5em
#let toc-depth = 3
```

Persian / RTL literary or scholarly book (6×9, right-edge binding, Persian folios):

```typst
#let book-lang = "fa"
#let book-dir = "rtl"
#let toc-title = "فهرستِ مطالب"
#let trim-width = 6in
#let trim-height = 9in
#let margin-top = 0.85in
#let margin-bottom = 0.85in
#let margin-inside = 0.9in
#let margin-outside = 0.65in
#let body-font = ("Athelas Arabic", "Amiri", "Noto Naskh Arabic", "Damascus", "Geeza Pro", "Adobe Caslon Pro", "Times New Roman")
#let heading-font = ("Vazirmatn", "Damascus", "SF Arabic", "Geeza Pro", "Adobe Caslon Pro", "Times New Roman")
#let body-size = 11pt
#let leading = 1.15em
#let first-line-indent = 1.5em
#let strong-stroke = 0pt         // set 0.25pt if compiling with Athelas Arabic
#let justify = true
#let hyphenate = false
#let chapter-start-recto = false
```

The three knobs that most affect page count and texture are `trim-width`, `body-size`, and `leading` — change those before touching margins or indent.

## Reference: EPUB

The EPUB is built from the same Markdown, so prose is byte-for-byte identical to print. Place `epub/style.css` in the project to override the bundled fallback. The fallback uses serif, left-aligned text, `1.4em` paragraph indent, scaled headings, `break-after: avoid`, and fluid images. For reflowable EPUB: prefer relative units over absolute, avoid fixed-width layouts and `position: fixed`, and keep reader font/line-height preferences flexible.

Covers are not generated. To add one, extend the `pandoc -t epub3` command with `--epub-cover-image=cover.jpg` (ideally 1600×2560 px).

After building, validate: `unzip -l build/book.epub` (mimetype, content.opf, nav.xhtml, chapters); `unzip -p build/book.epub EPUB/content.opf` (title/author/language); `unzip -p build/book.epub EPUB/nav.xhtml` (all headings in the TOC). If a section is missing from the TOC, check its heading level is within `--toc-depth=2` and that it is a real `#` heading.

EPUB is reflowable — there are no pages, running heads, or folios. Do not try to replicate print pagination. The goal is identical prose and preserved structure (headings, blockquotes, footnotes, lists), not a facsimile of the PDF.

## Reference: troubleshooting

**"document did not converge within five attempts"** — a mutable `state` is being read from a page context while show rules update it. Never read `state` from a header/footer. Drive running heads and folios from read-only introspection: `here().page-numbering()` (returns `"none"`/`"i"`/`"1"` for the section), `here().page()` + `calc.even()` for verso/recto, `query(heading).filter(h => h.level == 1).filter(h => h.location().page() <= p).last()` for the current chapter, `query(heading).any(h => h.level == 1 and h.location().page() == p)` for opener detection, and `counter(page).at(here())` for the folio value. Reserve `state` for content-level flags read and written in document order.

**Body page shows "0"** — the counter was reset with `update(0)`. Use `#counter(page).update(1)`.

**Blank page before the first chapter or between front matter and body** — two stacked page breaks. Make chapter-open breaks weak: `pagebreak(weak: true)` (skipped when already at the top). Keep `weak: false` only for content blocks that must always land on their own page.

**Unknown font family** — the named font is not installed where Typst runs. Run `typst fonts` and use an exact family name, or install the font.

**Folio or running head on a page it should not be** — for folios, ensure blind pages use `#set page(numbering: none)`. For running heads, gate the header on `here().page-numbering() == "1"` and on opener detection.

**Chapters not starting where expected / surprise blanks in recto mode** — with `chapter-start-recto = false`, chapters open on the next page. With `true`, `pagebreak(to: "odd")` forces recto pages and inserts blank versos (expected for print). Only `#` headings open chapters; a `##` subheading or bolded paragraph does not.

**Pandoc: "unknown output format: typst"** — Pandoc is too old (Typst writer needs ≥ 3.2). Upgrade and ensure it precedes any older Pandoc on PATH.

**TOC shows physical page numbers instead of restarted arabic** — keep `#outline()` before the roman→arabic restart and use `update(1)`. Typst's outline formats each heading's number with that section's numbering.

**TOC feels cramped or jammed onto one page** — never shrink TOC margins or set `leading < 1.15em` / tight entry gaps (`< 0.8em`) to force a Table of Contents onto 1 page. Give every TOC entry generous vertical separation (`above: 0.82em, below: 0.92em`, `row-gutter >= 5.5pt` for subtitles) and let it flow cleanly onto 2+ pages.

**First paragraph after a heading is indented** — the no-indent flag is set only by level-1 headings and consumed by exactly one paragraph. If an epigraph or ornament sits between heading and first paragraph, it consumes the flag; extend the level-2/3 show rules if the book wants no-indent after those too.

General debugging order: compile directly and read the full error; isolate the failing construct in a minimal `.typ` before editing the template; verify with `pdftotext` and `-bbox` (images may not be viewable); recompile after each change and confirm the convergence warning is gone, not just that a PDF appeared.
