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

## Materialize the support files (required first step)

This skill ships as a single file, so the four support files must be written to disk before the first build. Create a `book-production/` directory in or beside the project, preserving this relative structure (so `build.py` finds `assets/` via its own location):

```
book-production/
├── scripts/build.py
├── assets/typst/book.typ
├── assets/typst/meta.example.typ
└── assets/epub/style.css
```

Write each file EXACTLY as shown below. Reuse an already-materialized `book-production/` directory when one exists.

### book-production/scripts/build.py

```python
#!/usr/bin/env python3
"""
Build a print-ready PDF and a reflowable EPUB from a Markdown manuscript.

Part of the book-production skill. This script NEVER modifies the manuscript.
It only reads the editable Markdown sources and meta.typ config, and writes
generated artifacts under build/ (safe to delete and regenerate).

Project layout (relative to the project directory):

    manuscript/front.md   — front matter prose (dedication, preface, …)
    manuscript/body.md    — the book body (chapters)        [required]
    manuscript/back.md    — back matter (appendices, notes, …)
    meta.typ              — editable typesetting + metadata config
    epub/style.css        — optional EPUB stylesheet (bundled fallback used otherwise)

    build/                — generated (do not hand-edit)
        book.pdf          — print-ready PDF
        book.epub         — reflowable EPUB

Usage:

    python3 build.py [--project DIR] [--skip-pdf] [--skip-epub]

Requirements (on PATH): `typst` (>= 0.15) and `pandoc` (>= 3.2, for the Typst writer).
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_ROOT / "assets" / "typst" / "book.typ"
FALLBACK_CSS = SKILL_ROOT / "assets" / "epub" / "style.css"

# Book metadata keys shared by meta.typ and EPUB metadata.
META_KEYS = {
    "book-title": "title",
    "book-subtitle": "subtitle",
    "book-author": "author",
    "book-publisher": "publisher",
    "book-year": "date",
    "book-isbn": "isbn",
    "book-lang": "lang",
    "book-dir": "dir",
}


def find_tool(name: str) -> str | None:
    """Return the executable path for a tool, or None if not on PATH."""
    return shutil.which(name)


def require_tool(name: str) -> str:
    path = find_tool(name)
    if path is None:
        sys.exit(f"error: required tool '{name}' not found on PATH")
    return path


def read_meta(meta_typ: Path) -> dict[str, str]:
    """Extract book-title, book-author, … string bindings from meta.typ."""
    text = meta_typ.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for key in META_KEYS:
        m = re.search(rf'#let\s+{re.escape(key)}\s*=\s*"([^"]*)"', text)
        if m:
            out[key] = m.group(1)
    return out


def locate_manuscript(project: Path) -> dict[str, Path]:
    """Locate front/body/back Markdown sources.

    Checks manuscript/ first, then the project root.
    """
    found: dict[str, Path] = {}
    for name in ("front", "body", "back"):
        cand = project / "manuscript" / f"{name}.md"
        if not cand.exists():
            cand = project / f"{name}.md"
        if cand.exists():
            found[name] = cand
    return found


def run(cmd: list[str], cwd: Path) -> None:
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        sys.exit(f"error: command failed (exit {result.returncode}): {' '.join(cmd)}")


def build_pdf(project: Path, build_dir: Path, manuscripts: dict[str, Path]) -> None:
    pandoc = require_tool("pandoc")
    typst = require_tool("typst")

    meta_typ = project / "meta.typ"
    if not meta_typ.exists():
        sys.exit("error: meta.typ not found in project directory")

    build_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy the editable config into the build directory.
    shutil.copyfile(meta_typ, build_dir / "meta.typ")
    print("copied meta.typ -> build/meta.typ")

    # 2. Convert each manuscript fragment to a Typst fragment (empty stub if omitted).
    for name in ("front", "body", "back"):
        dst = build_dir / f"{name}.typ"
        if name not in manuscripts:
            dst.write_text("", encoding="utf-8")
            continue
        src = manuscripts[name]
        run(
            [
                pandoc,
                str(src),
                "-f", "markdown+smart",
                "-t", "typst",
                "--wrap=none",
                "-o", str(dst),
            ],
            cwd=project,
        )
        print(f"converted {src.name} -> build/{name}.typ")

    # 3. Copy the print template and compile.
    shutil.copyfile(TEMPLATE, build_dir / "book.typ")
    typst_cmd = [typst, "compile"]
    fonts_dir = project / "fonts"
    if fonts_dir.is_dir():
        typst_cmd += ["--font-path", str(fonts_dir)]
    typst_cmd += ["book.typ", "book.pdf"]
    run(typst_cmd, cwd=build_dir)
    print("built build/book.pdf")


def set_epub_rtl_progression(epub_path: Path) -> None:
    """Ensure OPF spine carries page-progression-direction='rtl' and XHTML carries dir='rtl'."""
    import zipfile

    tmp_path = epub_path.with_suffix(".tmp.epub")
    with zipfile.ZipFile(epub_path, "r") as zin, zipfile.ZipFile(tmp_path, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith(".opf"):
                text = data.decode("utf-8")
                if "page-progression-direction=" not in text:
                    text = re.sub(
                        r"<spine\b([^>]*)>",
                        r'<spine\1 page-progression-direction="rtl">',
                        text,
                        count=1,
                    )
                data = text.encode("utf-8")
            elif item.filename.endswith(".xhtml"):
                text = data.decode("utf-8")
                if 'dir="rtl"' not in text:
                    text = re.sub(
                        r"<html\b([^>]*)>",
                        r'<html\1 dir="rtl">',
                        text,
                        count=1,
                    )
                data = text.encode("utf-8")
            compress = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(item, data, compress_type=compress)
    tmp_path.replace(epub_path)


def build_epub(project: Path, build_dir: Path, manuscripts: dict[str, Path]) -> None:
    pandoc = require_tool("pandoc")

    # Front matter first, body, then back matter, in a single EPUB.
    ordered = [manuscripts[name] for name in ("front", "body", "back") if name in manuscripts]
    if not ordered:
        sys.exit("error: no manuscript files found; nothing to convert to EPUB")

    build_dir.mkdir(parents=True, exist_ok=True)
    meta = read_meta(project / "meta.typ")
    book_lang = meta.get("book-lang", "en") or "en"
    book_dir = meta.get("book-dir", "ltr") or "ltr"

    css = project / "epub" / "style.css"
    if not css.exists():
        css = FALLBACK_CSS

    epub_out = build_dir / "book.epub"
    cmd = [
        pandoc,
        *[str(p) for p in ordered],
        "-f", "markdown+smart",
        "-t", "epub3",
        "--toc",
        "--toc-depth=2",
        "--css", str(css),
        "--metadata", f"title={meta.get('book-title', 'Untitled')}",
        "--metadata", f"author={meta.get('book-author', '')}",
        "--metadata", f"publisher={meta.get('book-publisher', '')}",
        "--metadata", f"lang={book_lang}",
        "--metadata", f"dir={book_dir}",
        "-o", str(epub_out),
    ]
    if meta.get("book-subtitle"):
        cmd += ["--metadata", f"subtitle={meta['book-subtitle']}"]
    if meta.get("book-year"):
        cmd += ["--metadata", f"date={meta['book-year']}"]

    run(cmd, cwd=project)
    if book_dir == "rtl":
        set_epub_rtl_progression(epub_out)
    print("built build/book.epub")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build print PDF + EPUB from a Markdown manuscript.")
    parser.add_argument("--project", default=".", help="project directory (default: cwd)")
    parser.add_argument("--skip-pdf", action="store_true", help="skip the print PDF build")
    parser.add_argument("--skip-epub", action="store_true", help="skip the EPUB build")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    build_dir = project / "build"

    manuscripts = locate_manuscript(project)
    if "body" not in manuscripts:
        sys.exit("error: no body manuscript found (manuscript/body.md or body.md)")

    print(f"Project: {project}")
    print(f"Found manuscript files: {', '.join(sorted(manuscripts))}")

    if not args.skip_pdf:
        print("\n== Building print PDF ==")
        build_pdf(project, build_dir, manuscripts)

    if not args.skip_epub:
        print("\n== Building EPUB ==")
        build_epub(project, build_dir, manuscripts)

    print("\nDone. Outputs in build/")


if __name__ == "__main__":
    main()
```

### book-production/assets/typst/book.typ

```typst
// ============================================================================
//  book.typ — professional book typesetting template
//  Part of the book-production skill.
//
//  This is a TEMPLATE, not a manuscript. It reads four generated fragments,
//  all written by scripts/build.py into the same directory:
//    meta.typ   : #let bindings (title, trim size, fonts, spacing, …)
//    front.typ  : Pandoc-generated front-matter prose (dedication, preface…)
//    body.typ   : Pandoc-generated manuscript body (chapters)
//    back.typ   : Pandoc-generated back-matter prose (notes, appendices…)
//
//  Regenerate from meta.typ. Do not hand-edit prose here.
// ============================================================================

#import "meta.typ": *

// ----------------------------------------------------------------------------
//  Base typography & BiDi helpers
// ----------------------------------------------------------------------------
#let is-rtl = book-dir == "rtl"
#let text-dir = if is-rtl { rtl } else { ltr }
#let body-num-style = if is-rtl { "۱" } else { "1" }
#let front-num-style = if is-rtl { "۱" } else { "i" }

// Wrap embedded LTR spans inside RTL Persian prose so trailing punctuation
// and parentheses never mirror across direction boundaries.
#let en(body) = text(dir: ltr, lang: "en")[#body\u{200E}] + "\u{200F}"

#set text(
  font: body-font,
  size: body-size,
  lang: book-lang,
  dir: text-dir,
  hyphenate: if is-rtl { false } else { hyphenate },
  kerning: true,
  ligatures: true,
  // Widow/orphan control. Typst avoids single lines at page top/bottom by
  // default; these costs tune how aggressively. 0% relaxes the preference.
  costs: (widow: widow-cost, orphan: orphan-cost),
)

#show strong: it => {
  if strong-stroke > 0pt {
    set text(weight: "bold", stroke: strong-stroke + text.fill)
    it.body
  } else {
    set text(weight: "bold")
    it.body
  }
}

#set par(
  justify: justify,
  leading: leading,
  first-line-indent: first-line-indent,
)

#set footnote(numbering: body-num-style)

// ----------------------------------------------------------------------------
//  Running head for the header (small capitals for LTR; clean regular for RTL)
// ----------------------------------------------------------------------------
#let run-head(body) = {
  set text(size: 0.85em, tracking: if is-rtl { 0em } else { 0.06em })
  if is-rtl { body } else { smallcaps(body) }
}

// ----------------------------------------------------------------------------
//  Page geometry, running heads, folios
//
//  The folio uses Typst's built-in page numbering:
//    - "none" on blind title pages
//    - front-num-style in front matter ("i" LTR / "۱" RTL)
//    - body-num-style  in body and back matter ("1" LTR / "۱" RTL, restarted)
//
//  The running head is driven by read-only introspection (page-numbering and
//  heading queries), so layout always converges.
// ----------------------------------------------------------------------------
#set page(
  width: trim-width,
  height: trim-height,
  binding: if is-rtl { right } else { left },
  margin: (
    top: margin-top,
    bottom: margin-bottom,
    inside: margin-inside,
    outside: margin-outside,
  ),
  numbering: body-num-style,
  number-align: center + bottom,
  header: context {
    let h = here()
    let style = h.page-numbering()
    if style != body-num-style {
      // Blind title pages and front matter carry no running head.
      []
    } else {
      let p = h.page()
      let headings = query(heading)
      let l1 = headings.filter(x => x.level == 1)
      // A page that carries a level-1 heading is a chapter opener → blind head.
      let opener = l1.any(x => x.location().page() == p)
      if opener {
        []
      } else if calc.even(p) {
        // Verso: book title.
        run-head[#book-title]
      } else {
        // Recto: current chapter title.
        let current = l1.filter(x => x.location().page() <= p).last()
        if current != none {
          run-head(current.body)
        } else {
          run-head[#book-title]
        }
      }
    }
  },
)

// First paragraph after a chapter opening carries no indent. Content-level
// state: updated and consumed in document order, never read from a page
// context, so layout converges.
#let after-heading = state("after-heading", false)

// ----------------------------------------------------------------------------
//  Chapter openings (level-1 headings)
// ----------------------------------------------------------------------------
#show heading.where(level: 1): it => {
  if chapter-start-recto {
    pagebreak(to: "odd")
  } else {
    // Weak break: start a fresh page, but skip the break if already at the top
    // (prevents blank pages when a heading follows an explicit pagebreak).
    pagebreak(weak: true)
  }

  after-heading.update(true)

  set text(font: heading-font, size: chapter-size, weight: "regular", hyphenate: false)
  set par(first-line-indent: 0pt, justify: false)

  // Chapter drop: push the opening down from the top of the page.
  block(above: chapter-drop, below: 0.6em)[
    #it.body
  ]
}

// Sub-level headings: quiet, text-like.
#show heading.where(level: 2): it => {
  set text(font: heading-font, size: 1.05em, weight: "medium", hyphenate: false)
  set par(first-line-indent: 0pt)
  block(above: 1.1em, below: 0.35em, it.body)
}

#show heading.where(level: 3): it => {
  set text(font: heading-font, size: 1.0em, weight: "medium", hyphenate: false)
  set par(first-line-indent: 0pt)
  block(above: 0.9em, below: 0.3em, it.body)
}

#show par: it => {
  if after-heading.get() {
    after-heading.update(false)
    set par(first-line-indent: 0pt)
  }
  it
}

// ----------------------------------------------------------------------------
//  Structural pages (front matter, generated from metadata)
// ----------------------------------------------------------------------------

// Half-title: book title alone, near the top.
#let half-title = block[
  #v(1.6in)
  #set text(font: heading-font, size: title-size)
  #set par(justify: false, first-line-indent: 0pt)
  #book-title
]

// Title page.
#let title-page = block[
  #v(2.2in)
  #set par(justify: false, first-line-indent: 0pt)
  #set text(font: heading-font)
  #text(size: title-size)[#book-title]
  #if book-subtitle != "" [
    #v(0.35em)
    #text(size: 1.2em)[#book-subtitle]
  ]
  #v(0.9in)
  #text(size: 1.15em)[#book-author]
  #if book-series != "" [
    #v(0.3em)
    #text(size: 0.9em)[#book-series]
  ]
  #v(0.7in)
  #text(size: 0.9em)[#book-publisher]
]

// Copyright page.
#let copyright-page = block[
  #v(0.9in)
  #set text(size: 0.82em)
  #set par(justify: false, first-line-indent: 0pt, leading: 1.5em)
  #book-title#if book-subtitle != "" [#linebreak()#book-subtitle]
  #linebreak()
  #linebreak()
  #if is-rtl and book-lang == "fa" [
    © #book-year #book-author
    #linebreak()
    تمامیِ حقوق محفوظ است.
    #linebreak()
    #linebreak()
    ناشر: #book-publisher
    #if book-isbn != "" [
      #linebreak()
      شابک: #book-isbn
    ]
    #linebreak()
    #book-edition
  ] else [
    Copyright © #book-year #book-author
    #linebreak()
    All rights reserved.
    #linebreak()
    #linebreak()
    Published by #book-publisher.
    #if book-isbn != "" [
      #linebreak()
      ISBN #book-isbn
    ]
    #linebreak()
    #book-edition
  ]
]

// ----------------------------------------------------------------------------
//  Document assembly
// ----------------------------------------------------------------------------

// — Title pages (blind: no folio, no running head) —
#set page(numbering: none)
#half-title
#pagebreak(weak: false)
#title-page
#pagebreak(weak: false)
#copyright-page
#pagebreak(weak: false)

// — Front matter (roman folios LTR / Persian folios RTL, no running heads) —
#set page(numbering: front-num-style)
#outline(
  title: toc-title,
  depth: toc-depth,
)
#pagebreak(weak: true)

// Author-provided front prose (dedication, epigraph, preface, foreword…).
#include "front.typ"

// — Body (Arabic/Persian folios, restart at 1) —
#set page(numbering: body-num-style)
#counter(page).update(1)
#include "body.typ"

// — Back matter (continues Arabic folios) —
#include "back.typ"
```

### book-production/assets/typst/meta.example.typ

```typst
// ============================================================================
//  meta.typ — book metadata and typesetting configuration
//
//  Copy this file into the project root and edit the values. Every binding is
//  optional in the sense that the template falls back to a default when a
//  value is absent, but define the ones that matter for your book.
//
//  The same file drives the print PDF (read by book.typ) and, via the build
//  script, the EPUB metadata (title/author/publisher extracted by regex).
// ============================================================================

// — Metadata (used on title/copyright pages and in EPUB metadata) —
#let book-title = "The Anatomy of Rivers"
#let book-subtitle = "A Field Study of Watershed Memory"
#let book-author = "Author Name"
#let book-series = ""            // e.g. "Collected Works"; empty = omitted
#let book-edition = "First Edition"
#let book-year = "2026"
#let book-publisher = "Publisher Name"
#let book-isbn = ""              // empty = omitted from copyright page
#let book-lang = "en"            // "en" for English, "fa" for Persian
#let book-dir = "ltr"            // "ltr" for left-to-right, "rtl" for Persian/Arabic
#let toc-title = "Contents"      // e.g. "فهرستِ مطالب" for Persian

// — Trim size and margins —
#let trim-width = 5.5in          // page width  (novel trade: 5.5–6in)
#let trim-height = 8.5in         // page height (novel trade: 8–8.5in)
#let margin-top = 0.85in
#let margin-bottom = 0.85in
#let margin-inside = 0.9in       // gutter side; usually larger than outside
#let margin-outside = 0.65in

// — Typography —
#let body-font = ("Athelas Arabic", "Amiri", "Noto Naskh Arabic", "Damascus", "Geeza Pro", "Adobe Caslon Pro", "Liberation Serif", "Times New Roman")
#let heading-font = ("Vazirmatn", "Damascus", "SF Arabic", "Geeza Pro", "Adobe Caslon Pro", "Liberation Serif", "Times New Roman")
#let body-size = 10.5pt
#let leading = 1.4em
#let first-line-indent = 1.5em
#let strong-stroke = 0pt         // set 0.25pt when using Athelas Arabic bold
#let justify = true              // false = ragged right/left
#let hyphenate = true

// — Widow/orphan control —
#let widow-cost = 1000%          // penalty for a lone last line at page top
#let orphan-cost = 1000%         // penalty for a lone first line at page bottom

// — Chapters —
#let chapter-start-recto = false // true = chapters open on right-hand (odd) pages
#let chapter-drop = 2.0in        // distance from page top to chapter heading
#let chapter-size = 1.6em        // chapter heading size
#let title-size = 1.9em          // half-title / title-page size
#let toc-depth = 2               // Contents depth (1 = chapters only)
```

### book-production/assets/epub/style.css

```css
/* ==========================================================================
   book-production — default EPUB stylesheet
   A clean, reflowable, reader-agnostic baseline for novels, literary
   nonfiction, and academic books. Override by placing epub/style.css in the
   project directory (the build script prefers it over this fallback).
   ========================================================================== */

body {
  margin: 0;
  padding: 0;
  font-family: serif;
  font-size: 1em;
  line-height: 1.5;
  /* Avoid justified text in reflowable EPUB: ragged start edge is more readable
     on narrow screens and avoids rivers in the gutter. */
  text-align: start;
  hyphens: auto;
}

:root[lang="fa"] body,
html[lang="fa"] body,
[dir="rtl"] body,
body[dir="rtl"] {
  direction: rtl;
  font-family: "Vazirmatn", "Amiri", "Noto Naskh Arabic", "Geeza Pro", serif;
  line-height: 1.75;
  hyphens: none;
}

p {
  margin: 0 0 0.8em;
  text-indent: 1.4em;
}

h1, h2, h3, h4, h5, h6 {
  font-family: serif;
  font-weight: normal;
  line-height: 1.25;
  text-align: start;
  text-indent: 0;
  margin: 1.5em 0 0.6em;
  page-break-after: avoid;
  break-after: avoid;
}

h1 {
  font-size: 1.6em;
  margin-top: 2em;
}

h2 { font-size: 1.3em; }
h3 { font-size: 1.15em; }
h4 { font-size: 1.05em; font-style: italic; }

.title-block {
  text-align: center;
  margin: 3em 0;
}

.title-block .title {
  font-size: 1.9em;
  font-weight: normal;
  line-height: 1.3;
  margin: 0 0 0.4em;
}

.title-block .subtitle {
  font-size: 1.15em;
  font-style: italic;
  margin: 0 0 1.5em;
}

.title-block .author {
  font-size: 1.1em;
  margin: 0 0 1em;
}

.title-block .publisher {
  font-size: 0.9em;
  margin: 0;
}

blockquote {
  margin: 1em 1.5em;
  font-style: normal;
}

pre, code {
  font-family: monospace;
  font-size: 0.9em;
}

ul, ol {
  margin: 0.8em 0;
  margin-inline-start: 1.5em;
  padding: 0;
}

li {
  margin: 0.3em 0;
}

hr, .rule {
  border: none;
  border-top: 1px solid #999;
  margin: 1.5em auto;
  width: 30%;
}

.footnotes {
  margin-top: 2em;
  font-size: 0.9em;
  border-top: 1px solid #ccc;
  padding-top: 1em;
}

.footnotes p {
  text-indent: 0;
  margin: 0.4em 0;
}

img {
  max-width: 100%;
  height: auto;
}
```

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

**First paragraph after a heading is indented** — the no-indent flag is set only by level-1 headings and consumed by exactly one paragraph. If an epigraph or ornament sits between heading and first paragraph, it consumes the flag; extend the level-2/3 show rules if the book wants no-indent after those too.

General debugging order: compile directly and read the full error; isolate the failing construct in a minimal `.typ` before editing the template; verify with `pdftotext` and `-bbox` (images may not be viewable); recompile after each change and confirm the convergence warning is gone, not just that a PDF appeared.
