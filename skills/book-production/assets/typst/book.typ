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

#show align.where(alignment: center): set par(justify: false, first-line-indent: 0pt)
#show figure: set block(above: 1.5em, below: 2.35em)
