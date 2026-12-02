---
name: persian-translation
description: Translate scholarly, literary, technical, or general texts into idiomatic,
  calque-free Persian (Farsi) with strict SOV syntax reconfiguration, English-to-Persian
  morphosyntactic rules, script purity, bottom-of-page footnote discipline, and clean
  RTL/BiDi typesetting across Typst PDF, Word (.docx), and EPUB 3.
---

# Persian Translation & RTL Typesetting

Produce publication-grade English-to-Persian (or multilingual-to-Persian) translations that read as natively conceived in educated Persian—preserving 100% of the source author's meaning, tone, register, and punctuation while rebuilding sentence geometry to fit Persian grammar and shipping clean right-to-left typography.

Pair this skill with `natural-persian-prose`, `avoid-ai-writing`, and `book-production`.

Reference files in this skill:
- `references/persian-arabic-export-integrity.md` — Unicode, BiDi direction, localized footnotes, and native renderer verification gate.
- `references/ai-literary-translation-evidence-and-calibration.md` — Empirical translation hazards (paired-dash sub-clause retention, voice collapse, hedging preservation, contextual idiom accuracy).

---

## 1. Fidelity, Register & Footnote Discipline

1. **Zero Silent Omissions or Unauthorized Glosses:** Translate 100% of source paragraphs, headings, captions, and author footnotes. Never smuggle translator explanations, unprinted dates, or inline phonetic transliterations (`(اس‌آی‌اس)`) into the author's prose.
2. **Preserve Source Anomalies, Calendars & Units:** Keep the source author's printed years (do not silently convert `1953` into `۱۳۳۲` in body prose unless explicitly asked), imperial units (`miles` → `مایل`), epistemic hedges (`reportedly` → `بنا بر گزارش‌ها`), and exclamation parity (`fa_excl <= en_excl`). Put historical clarifications or date conversions in bottom-of-page Translator Footnotes or Back-Matter Endnotes.
3. **Holy Reading Flow — Relocate Unfamiliar Acronyms:** Use established Iranian forms inline (`کاگ‌ب`, `سیا`, `ام‌آی۶`, `ب‌ام‌و`, `ددت`, `آشویتس`, `ورشو`), and move unfamiliar foreign acronyms or original-language terms (`SIS`, `GCHQ`, `Undercoding`) cleanly into bottom-of-page footnotes (`#en[...]` BiDi-safe spans) so nothing breaks the reader's concentration.
4. **Zero Synonym-Doubling (Hendiadys) & Register Fidelity:** Render one crisp English concept with one exact Persian word—never pad `ponder` into `درنگ و تأمل کند` or `cliché` into `کلیشه‌ای و لوس`. Keep dry narration understated and street vernacular idiomatic without mixing low slang (`تابلو`, `دوزاری`) into serious prose.

---

## 2. Persian Syntax Reconfiguration (`ERR-067` & `ERR-068`)

Purging vocabulary calques (`توسطِ`, `می‌باشد`) is not enough if English **SVO** sentence skeletons survive underneath.

1. **Reconfigure Sentence Boundaries Freely:** Whenever an English sentence becomes breathless or tangled in Persian (35+ words, nested `، که` chains, stacked abstract nouns), **split, merge, or reorder sentences** so every Persian sentence moves naturally on active Persian verbs while preserving 100% of the English tone and content.
2. **Enforce Strict Persian SOV Clause Order (`Time → Place → Manner/Purpose → Object → Verb`):**
   - **Zero post-verbal tails:** Never hang `برایِ ...` or `رو به ...` after a finite verb (`بودند برای در امان ماندن از...` → place purpose before the verb or in a clean appositive; `پنجره‌ای می‌شود رو به X` → `دریچه‌ای رو به X باز می‌کند`).
   - **Zero post-verbal coordination splits (`X است و Y`):** Keep compound subjects/predicates before the closing verb (`تنها X و Y می‌ماند`, never `فقط X است و Y که...`).
   - **Zero English fronted participials or mid-subject interrupts:** Convert `Suspended in X, the figures...` (`فیگورها، معلق در X، ...`) into integrated adverbials or Ezafe phrases (`فیگورها در تعلیقِ همین بیداری...`).
   - **Zero split `Noun + Infinitive + که` fragments or 20-word subject chains:** Convert colon gerund fragments (`زیر نور سیگنالی ماندن که...`) into finite clauses (`سیگنالی بر ما می‌تابد که...`), and turn heavy subject chains into **Topic/Condition (`وقتی ...`) → Main Clause (`ارزشش ... است`)**.
   - **Fix metonymic subjects:** Write `صورت کسانی که دور گوشی جمع شده‌اند`, not `صورت‌هایی که دور گوشی جمع شده‌اند`.

---

## 3. Morphosyntax & Dialogue Rules (`ERR-061`–`ERR-063`, `ERR-069`)

1. **Indirect Speech Retains Original Tense:** English shifts reported verbs backward (*"He said he **was** busy"*, *"She knew he **would** come"*). Persian keeps the speaker's original present or future tense (`گفت سرش شلوغ **است**`, `می‌دانست که او **می‌آید**`), reserving past perfect (`رفته بود`) only for actions already completed before the utterance.
2. **Inanimate Plural Subjects Take Singular Verbs:** Standard Persian uses singular verbs for plural inanimate nouns, ideas, and time units (`برگ‌ها ریخت`, `سال‌ها گذشت`, `ساختمان‌ها فروریخت` — not `ریختند`/`گذشتند`).
3. **Resumptive Pronouns in `که` Clauses (`ضمیرِ بازگشتی`):** Never copy English dangling prepositions (*"the house he lived in"*). Keep the returning pronoun inside the relative clause (`خانه‌ای که **در آن** زندگی می‌کرد`, `کسی که **با او** حرف زدم`).
4. **Cause, Condition & Concession Before Result:** Lead with `اگر` / `چون` / `با اینکه` before the main clause (`اگر واجب نیست، زنگ نزن`; `چون حالش بد بود، زود رفت`), rather than hanging trailing `زیرا که` / `مگر اینکه` after a completed SOV verb.
5. **Definiteness (`یک`, `آن`, Specific `را`):** Keep predicate nouns bare (`معلم است`, never `یک معلم است`; `در کسوتِ وکیل`, never `به‌عنوانِ یک وکیل`). Don't render every *the* as `آن`, and distinguish generic objects (`کتاب می‌خوانم`) from definite marked objects (`کتاب را خواندم`).
6. **Drop Redundant Body-Part Possessives:** Omit stacked `-ش` suffixes when the actor is obvious (`دست در جیب کرد`, `سر تکان داد`, `چشم بست`).
7. **Three-Way Passive Conversion (Never `توسطِ`):** Convert English *by*-passives in priority order: (a) active verb with named agent (`اشتازی جذبش کرد`), (b) impersonal 3rd-person plural (`دستگیرش کردند`, `در را زدند`), or (c) agentless `شدن` (`در بسته شد`).
8. **Dialogue & Complex Predicates:** Pre-pose direct dialogue with colons (`گفت: ...`, never colon before indirect speech `گفت فردا می‌آید`; replace post-posed `...، گفت.`), front-load counterfactuals (`انگار اگر ... نبود، حالا ...`), and never split complex predicates with ezafe + `را` (`من را صدا نمی‌زند`, never `صدایِ من را نمی‌زند`).

---

## 4. Script Purity, Anti-Calque & AI-Slop Audit

- **Persian Unicode & Punctuation:** Use Persian `ی` (U+06CC) and `ک` (U+06A9) only (zero `ي`/`ك`/`ة` or presentation forms). Use `،`, `؛`, `؟`, `«...»` (nested `‹...›`), Persian digits `۰–۹`, decimal `٫`, and thousands `٬`. Preserve 1:1 source em-dashes (`—`) in translations, keep zero punctuation immediately before `را` (`، را` / `— را` = 0), enforce `ZWNJ` (`\u200c`) on `می‌`/`نمی‌`/`برمی‌` and `-ها`, and never place `ZWNJ` next to kasreh (`ِ`).
- **Automated Audit Gate:** Run both deterministic linters before shipping:
  ```bash
  python3 skills/natural-persian-prose/scripts/audit_persian.py <file> --strict
  python3 skills/avoid-ai-writing/scripts/scan_slop.py <file> --lang fa --context academic
  ```

---

## 5. Persian & Bilingual Typesetting Rules (Typst, Word, EPUB)

1. **Right-to-Left Page & Binding Geometry:**
   - **Typst:** `#set text(lang: "fa", dir: rtl)`, `#set page(binding: right, numbering: "۱")`, disable `smallcaps()` on Persian running headers, and use `book-production` (`book-lang = "fa"`, `book-dir = "rtl"`).
   - **Word (`.docx`):** Set `<w:bidi/>` on paragraphs, `<w:rtl/>` on Persian runs, `<w:rtl w:val="0"/>` + `<w:lang w:val="en-US"/>` on split LTR spans, native `word/footnotes.xml` footnotes, and zero `<w:jc w:val="left"/>` on RTL body prose.
   - **EPUB 3:** Set `lang="fa"`, `dir="rtl"`, CSS `text-align: start` / `margin-inline-start`, and `page-progression-direction="rtl"` on `<spine>` in `.opf`.
2. **Cross-Platform Font Pairing (`0` fallback leaks):**
   - *Modern / Editorial / Study Docs:* `("Vazirmatn", "SF Arabic", "Geeza Pro", "Times New Roman")` — true-weight static fonts need zero synthetic bold stroke.
   - *Literary & Scholarly Books:* `("Athelas Arabic", "Amiri", "Noto Naskh Arabic", "Damascus", "Geeza Pro", "Adobe Caslon Pro", "Times New Roman")` (apply `0.25pt` `#show strong` stroke only when using `Athelas Arabic`).
3. **Typst Spacing & Paragraph-Gap Collapse Law:** Typst collapses consecutive block gaps to `max(below_prev, above_next)`. For unindented block paragraphs (guides, reports), set `below >= 1.6× leading` (`~20.5pt` FA) so paragraphs never fuse; for literary books, use continuous `1.5em` first-line indents (`first-line-indent: 0pt` after headings, quotes, lists, and tables).
4. **BiDi Mixed-Script Safety:**
   - Wrap inline Latin terms in `#let en(body) = text(dir: ltr, lang: "en")[#body\u{200E}] + "\u{200F}"` so trailing `)` never flips to `(`.
   - Never wrap Persian strings like `[صفحهٔ ۱]` inside LTR spans (reverses brackets to `]صفحهٔ ۱[`).
   - Never place an ASCII `.` right after `#en[...]` (visually reverses to `.Term`).
   - Introduce long (`> 55` char) Latin titles via colon (`: #en[...]`) or indented LTR blocks instead of wrapped RTL parentheses.
   - Anchor inline Typst em-dashes with `\u{2060}—`, glue inseparable phrases (`آنِ\u{00A0}واحد`), write prose year ranges as `(۱۸۲۰ تا ۱۸۲۳)`, terminate `#footnote[...];` with `;`, and reserve kasreh (`ِ`) for disambiguation (`پُل`, `گِرد`) and outer-guillemet ezafes (`»ِ`).
5. **Visual Proof Before Delivery:** Inspect `qpdf --check`, font embeddings (`typst compile` with zero missing-font warnings), selectable text extraction, and rendered PNG pages before delivering.
