---
name: natural-persian-prose
description: Canonical Persian (Farsi) syntax, morphosyntax, voice, anti-calque,
  anti-AI-slop, orthography, and Typst/DOCX/EPUB BiDi craft across all Persian and
  bilingual deliverables (pitch bibles, treatments, guild/legal registrations, essays,
  criticism, syllabi, handouts, translations, memos, emails). Always trigger whenever
  drafting, translating into, or revising substantive Persian text.
---

# Natural Persian Prose (Canonical Persian Linguistic & BiDi Core)

Write and edit Persian (Farsi) so it reads as natively conceived by an educated Iranian writer in the tradition of **Dariush Ashouri** and **Mehdi Sahabi**, unified with the author's prose discipline and clean RTL typography.

- For concrete Before/After surgery clinics and register benchmarks: read [What Good Persian (Farsi) Looks Like](references/what-good-farsi-is.md).
- For **BMP full-book Persian translations**: route to `bmp-master-translation/SKILL.md` (which imports this skill's `scripts/audit_persian.py` engine directly).
- For **original Iranian historiography, Constitutional/Pahlavi terminology & Shamsi chronology**: pair with `persian-writing/SKILL.md`.

---

## 1. True Persian SOV Syntax & Clause Reconfiguration (Top Priority)

Removing banned words (`توسطِ`, `می‌باشد`) is not enough if an English SVO skeleton survives underneath. Rebuild every sentence from a **Persian cognitive frame**:

> **Clause Spine:** `Condition / Cause / Time` → `Place` → `Actor (pro-drop when verb carries person)` → `Manner / Purpose / Prepositional Complement` → `Specific Object + را` → **`Finite Verb`**

1. **Free Sentence Reconfiguration**: Whenever an English sentence becomes long, breathless, or convoluted in Persian (35+ word multi-`که` chains, dangling-participle openers, stacked abstract nominalizations), freely split, merge, or reorder sentences inside living Persian idiom while preserving 100% of meaning, tone, and register.
2. **Zero Post-Verbal English Tails**: Never hang `برایِ ...`, `فقط برایِ اینکه...`, `رو به ...`, `با ...` comparisons (`فرق کرده بود با...`, `مقایسه‌اش کنم با...`), `به ...` complements (`اشاره کرد به...`, `زل زد به...`, `می‌گذرانم به نوشتنِ...`), or trailing `هنگامی که ...` after a finished finite verb.
3. **Zero Split Coordination (`X است و Y`), Comma-Wedged English Asides (`و، ...،`), Hidden Calque Skeletons, or Fronted Participles**: Keep compound subjects/predicates before the closing verb (`تنها X و Y می‌ماند`); eliminate **English-skeleton translationese clusters** (sentences with zero banned words that still copy English clause geometry: comma-wedged parentheticals right after `و`/`که` like `سیاسی و، بالاتر از همه، نژادی بود`, adverbs stranded in commas right after subjects like `یک پرسش، به‌ویژه، می‌توانست...`, abstract-plural copulas like `تداعی‌هایِ این واژه ... بود` → `بارِ معناییِ ... داشت`, bureaucratic `در تضاد/هدفِ ... قرار می‌گرفت` → `در تعارض بود`, stiff `همچون` for plain English *as a / like* or idioms like `همچون روزِ روشن` → `مثلِ روز روشن`, literal `بالاتر از همه` → `پیش از هر چیز` / `به‌ویژه`, **`who/what [pronoun] is/was` calques** like `به چیزی که هست افتخار کند` / `از کسی که بودم` → `به خودش افتخار کند` / `از خودِ قبلی‌ام`, **split existential-comparative calques** like `چیزایِ بدتری از [پاندمی‌ای که...] هست که آدم نگرانشون باشه` → `غصه‌هایِ بدتر از یه پاندمی که ... هم هست`, **purposive `raised/trained to [V]` calques** without `طوری/جوری` like `بزرگش کرده بود که...` → `طوری بارش آورده بود که...`, **bare intransitive English verb calques** missing a required Persian object like `دوباره می‌توانم بغل کنم` → `بغلشان کنم` / `آدم‌ها را بغل کنم`, and dead filler `یک‌جورهایی` for *kind of/sort of*); integrate English fronted adjuncts (`معلق در X، ...`) into native adverbials/ezafes; never split `Noun + Infinitive + که` (`سیگنالی بر ما می‌تابد که...`); fix un-Persian metonymic subjects (`صورت کسانی که...`).
4. **Zero Orphaned `را` or Stranded Double-`که`**: Keep `را` bound directly to its governing transitive verb (never front `این را` before an unrelated intransitive verb, never write `، را` or `— را`). Every `، که` clause must close its own verb before the main clause resumes.
5. **Seven Non-Negotiable Morphosyntactic Rules**:
   - **Indirect speech keeps original tense**: `گفت سرش شلوغ است` (never backshifted `بود` unless already past before the utterance).
   - **Singular verbs for inanimate plurals**: `برگ‌ها ریخت`, `سال‌ها گذشت`, `اتفاق‌ها ارث می‌رسد`.
   - **Resumptive pronouns (`ضمیرِ بازگشتی`) in `که` clauses**: `خانه‌ای که در آن زندگی می‌کرد`, `همکاری که با او حرف زدم`.
   - **Condition, cause, concession & counterfactuals first**: Lead with `اگر` / `چون` / `با اینکه` before the result.
   - **Bare predicates & definiteness**: `او معلم است` (never `او یک معلم است`), `در کسوتِ وکیل` (never `به‌عنوانِ یک وکیل`), singular counted nouns after numbers (`۵ نکتهٔ عینی`, never `۵ جزئیات`).
   - **Drop obvious body-part possessives**: `دست در جیب کرد`; render English *shook head* explicitly as `سرش را به دو طرف تکان داد`.
   - **Three-way passive conversion (never `توسطِ`)**: (1) active actor (`اشتازی جذبش کرد`) → (2) impersonal 3rd-person plural (`دستگیرش کردند`) → (3) agentless `شدن` (`در بسته شد`).

---

## 2. Voice, Dialogue, Complex Predicates & Anti-AI-Slop

- **Calibrate register temperature**:
  - *Pitch decks / treatments / copy*: Crisp, active contemporary Persian (`مهلتِ پنج‌ثانیه‌ای` not `پنجرهٔ زمانی`; `جانِ طنز` not `موتور کمدی`; `ضربهٔ نهایی` not `لطیفه`; `آنونس/تریلر` not `پیش‌پرده`; `دوسویه/چندمعنا` not `دوپهلو`).
  - *Syllabi & student guides*: Warm, direct Persian (`پیشینه و سرگذشتِ منبع` not `تبارشناسی`; `شک کردن به بدیهیات` not `آشنایی‌زدایی`; `پیوند زدن` not `مفصل‌بندی`; `هم‌سنجیِ چند منبع` not `مثلث‌بندی`; `بررسیِ دقیق` not `ممیزی`).
  - *Art criticism & contemporary theory*: Verify AI-assisted source quotes against primary publications; use established Iranian theory terms (`مرگ‌سیاست` *necropolitics*, `جهان‌هایِ مرگ`, `تصویرِ فقیر`, `هیتو اشتایرل`); avoid non-spatial `جایی که` calques and domain false friends (*isolate* → `از پیرامون جدا کردن`, *makeshift* → `دم‌دستی`, *worked in* → `اجرا شده`, *absorb* → `هضم کردن`).
  - *Literary / historical prose*: Proportionate to source—never ceremonial inflation on plain narration, never street slang (`تابلو`, `دوزاری افتادن`, `ایشالا`, `حلواحلوا`) in serious prose.
- **Dialogue & complex predicates**:
  - Pre-pose direct speech with colons (`گفت: فردا می‌آیم.`), NEVER put a colon before indirect speech (`گفت فردا می‌آید` / never `گفت: که...`), eliminate post-posed dialogue/thought tags (`...، گفت.`, `...، فکر کرد.`), and never comma-splice crying beats (`گریه می‌کند، ...` → `با گریه می‌گوید: ...`).
  - Never split complex predicates with ezafe + `را` (`من را صدا نمی‌زند`, never `صدایِ من را نمی‌زند`); use `سکس داشتن` (not `سکس کردن`), `لبخند زدن`, `بویِ X را حس کردن` (not `شنیدن`), `نگرانِ من است` (not `نگرانم است`), `اصلاً نمی‌داند` (not `ایده‌ای ندارد`), and finite subjunctive after `شروع کرد` (not gerund `شروع کرد به ...نِ`).
  - **Contextual transliteration, Western essay-speak & pop-culture titles**: Transliterate culturally anchored vocatives, **satirized Western essay-speak / academic / corporate buzzwords** (`«هاوِوِر»ها`, `«دِرفور»ها`, `سوشال کلایمر`, `ساب‌آلترن`, `هِدونیسم`, `هایپ‌من` — NEVER Persian/Arabic legalisms like `«به‌مقتضای»ها` or calques like `بالارویِ اجتماعی` / `بادم می‌کند`), Tehran/diaspora living loanwords, and **iconic Western TV/games/media** (`بِی‌واچ`, `اسنیک`, `هپی دیز`, `بچلر`, `یوزپلنگ`, `رینگِ کشتی‌کج`/`کشتی‌کج‌کار`, `اوریجین استوری`, `لاین زدن`, `اَفتِری`, `هنگ‌اور`, `ماشروم`, `بُردگیم`, `سوایپ`, `نوتیفیکیشن`, `ری‌پست`, `رویِ اسپیکر`, `دیت`, `پارتنر`, `پاندمی` in dialogue, `کلاب/پاب`, `«باس»`, `نت‌ورکینگ`, `«سول‌فود»`, `سوئینگ/باپ/راک`). Reject false friends (`عشایِ ربانیِ کاتولیک` not `«مَسِ کاتولیک»`, `فصلِ کافه‌تراس` not `فصلِ پاسیو`, `اپلای` not `اپلیکیشن`), keep narration vs. dialogue registers separated, and strip Persian-for-foreigners glosses.
  - **Think with your ear, cold-reader clarity & homograph vowels**: Read musical prose aloud mentally—keep blunt 1-word hits (`خَتم` with fatha, NEVER `مجلسِ ختم`; `حاشا کرد` vs. sluggish `زیرِ بار نرفت`), preserve English anaphora subjects, cut redundant verb-doubling, kill zero-banned-word gibberish (`لقبش برایِ مسخره کردن است` → `با این لقب مسخره‌اش می‌کنند`), fix intra-paragraph logic (`آشنا شده بود` before `شاید دوستش می‌شد`), and mark short vowels on high-risk homographs (`خَتم`, `پُرش`, `گِل`, `سُر`, `کُس`, `دِه`, `کُلفَت`, `دِیو`, `کِلی`, `دُوم`, `دَر`, `مَچ`). See [What Good Persian (Farsi) Looks Like](references/what-good-farsi-is.md).
  - **Deadlines & calendars**: Saturday evening is **`شنبه شب`** (NEVER `شبِ شنبه` = Friday evening).
- **Anti-AI-Slop Structural Gate**: Strip LLM-introduced `نه X، بلکه Y` and semicolon/imperative `Not X; Y` pivots (`نیست؛ ...`, `نکنید؛ ...`), theatrical aphorisms (`هالهٔ ابهام`, `پرده برمی‌دارد`, `لایه‌هایِ پنهان`, `بایگانیِ زنده`), compulsive triads, synonym-doubling (`X و Y` hendiadys), and spoon-feeding closers (`این نشان می‌دهد که...`, `به عبارتِ دیگر...`). Run `python3 avoid-ai-writing/scripts/scan_slop.py <file> --lang fa --context academic`.

---

## 3. Original Prose vs. Translation Punctuation

- **Original Persian prose**: Do **not** invent em-dashes (`—`) to splice clauses; use commas, semicolons (`؛`), parentheses, or separate sentences. Convert dates algorithmically to verified Solar Hijri.
- **Translations**: Source punctuation governs—preserve authentic source em-dashes and paired-dash parenthetical clauses 1:1 without inventing new dashes or stripping enclosed sub-clauses; preserve source imperial units (`مایل`) and printed calendar years unless author-directed otherwise.

---

## 4. Pure Persian Orthography & Typst / OpenXML / EPUB BiDi Craft

- **Script & punctuation**: Zero ASCII `, ; ? % ' " - /` or raw digits/Latin outside `#en[...]`; zero Arabic `ي` (`\u064a`), `ك` (`\u0643`), `ة` (`\u0629`), or Presentation Forms (`\ufb50`–`\ufeff`). Use `،`, `؛`, `؟`, `«...»` (`‹...›` nested), `٬`, `٫`, Persian digits `۰–۹`, outer ezafe `»ِ`, and zero punctuation before `را`.
- **Standard ZWNJ**: `می‌`/`نمی‌`/`برمی‌` prefixes; uniform `اینجا`, `آنجا`, `بی‌آنکه`, `همه‌چیز`, `هیچ‌چیز`, `به‌شدّت`, `به‌سادگی`, `به‌ویژه`, `به‌زودی`; zero kasreh+ZWNJ (`تحت‌الشعاع`, `عزت‌نفس`, `دم‌دستی`); unified spelling across multi-file projects.
- **Kasreh (`ِ`) policy scoped by font**:
  - *Classic `Athelas Arabic` print books*: Explicit ezafe kasreh (`ِ`) is standard on noun-modifier chains, homographs (`پُل`, `گِرد`), and outer guillemets (`»ِ`).
  - *Modern sans/editorial fonts (`Vazirmatn`, `Dastkhat Diamond`, `SF Arabic`)*: Reserve kasreh strictly for homograph disambiguation and outer-guillemet/complex ezafes—never speckle trivial prepositions (`رویِ`, `برایِ`).
- **Typst / DOCX / EPUB BiDi safety**:
  - Set `dir: rtl`, `lang: "fa"`, `binding: right` (`<w:bidi/>` in DOCX, `dir="rtl"` + `page-progression-direction="rtl"` in EPUB 3). Skip `smallcaps()` on Persian headers.
  - Fonts: `("Vazirmatn", "Dastkhat Diamond", "SF Arabic", "Geeza Pro", "Adobe Caslon Pro")` for modern editorial/screen docs; `("Athelas Arabic", "Damascus", "Adobe Caslon Pro", "Times New Roman")` (`0.25pt` synthetic stroke on `#show strong` for `Athelas Arabic`) for classic print books. Pass explicit `--font-path`.
  - Use `#let en(body) = text(dir: ltr, lang: "en")[#body\u{200E}] + "\u{200F}"`; never wrap Persian `[صفحهٔ ۱]` in LTR; never put `.` directly after `#en[...]`; introduce long (`> 55` char) Latin titles via `: #en[...]`; terminate `#footnote[...];` with `;`; prepend `\u{2060}` before inline Typst `—`; write prose year ranges as `(۱۸۲۰ تا ۱۸۲۳)`; run `repair_typst_pdf_text_layer` after `typst compile`.
  - In DOCX: explicit `<w:rtl/>` on FA runs, `<w:rtl w:val="0"/>` on LTR runs, `<w:b/><w:bCs/>`, `<w:i/><w:iCs/>`, `word/styles.xml` (`Heading1`–`3`), native `word/footnotes.xml`, `0` `<w:jc w:val="left"/>` on RTL paragraphs.

---

## 5. Mandatory One-Go Two-Brain Cold-Read & Hard Deterministic Gate

Never ship substantive Persian prose straight from the same drafting turn that stared at English source/notes. Before handing any deliverable to the author:
1. **Two-Brain Cold-Read (Break Translator's Blindness)**: Re-read the Persian output **cold with English hidden** (or via an independent read-only critic subagent seeing zero English) specifically hunting **English-skeleton translationese clusters** (`و، ...،`, stranded `، به‌ویژه،`, abstract-plural copulas, bloated `قرار می‌گرفت`, stiff non-simile `همچون`, breathless SVO chains), then verify 100% factual/semantic fidelity back against any source.
2. **Hard Deterministic Gates (Fail-On-Warn, Zero Advisory Bypass)**:
```bash
python3 natural-persian-prose/scripts/audit_persian.py <file-or-dir> --strict --fail-on-warn -v
python3 avoid-ai-writing/scripts/scan_slop.py <file> --lang fa --context academic
```
3. Visually inspect rendered PNGs (`pdftoppm -png -r 150` or Apple `PDFKit`) plus `pdffonts`/`qpdf --check`.
