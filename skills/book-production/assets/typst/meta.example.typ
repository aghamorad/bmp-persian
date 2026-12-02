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
