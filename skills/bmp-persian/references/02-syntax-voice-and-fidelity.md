# Phase 2: Lean Voice, Rhythm & Fidelity Card (Drafting Sheet)

**This is the ONLY linguistic sheet loaded while drafting chapters.** Mechanical calques and orthography traps are enforced deterministically by `audit_persian.py` + `run_all_gates.py` so your full working memory stays on **living Persian rhythm, voice, and 1:1 source meaning**. (Load [lexical-traps-and-register-reference.md](lexical-traps-and-register-reference.md) only for period vernacular, contemporary Tehran/diaspora dialogue, or Phase 4 audits.)

---

## 1. Think in Persian SOV Spine (Kill English-Skeleton Translationese Clusters on Draft #1)

> **Persian Clause Spine:** `Condition / Cause / Time` → `Place` → `Actor (pro-drop when verb carries person)` → `Manner / Purpose / Prepositional Complement` → `Specific Object + را` → **`Finite Verb`**

1. **Reconfigure English clause geometry freely**: Split 40+ word breathless SVO chains, unpack stacked `که` clauses and abstract nominalizations into crisp Persian beats powered by verbs—while keeping 100% of meaning, tone, irony, and punctuation parity.
2. **Zero post-verbal tails or split coordination**: Pull `برایِ ...`, `با ...` comparisons, `به ...` complements (`اشاره کرد به`, `زل زد به`), and trailing `هنگامی که ...` **before** the finite verb (allow heavy-NP shift only when a 15+ word trailing `که`-clause genuinely breathes better post-verbally). Keep `X و Y` together before the closing verb.
3. **Zero English-Skeleton Translationese Clusters**: Even with zero banned words, English micro-syntax leaks through when you mirror English commas, copulas, or prepositions:
   - Never wedge comma-bracketed asides right after `و` or `که` (`و، ...،`, `که، ...،`) or strand adverbs in commas after subjects (`یک پرسش، به‌ویژه، می‌توانست...`).
   - Never use abstract-plural subject + `بود` (`تداعی‌هایِ این واژه سیاسی ... بود`) where Persian wants an active verb (`این واژه بارِ معناییِ سیاسی ... داشت`).
   - Never bloat active verbs into `در تضاد/هدفِ/آماجِ/مدِّ نظر قرار گرفتن` compounds (`در تعارض بود`, `حمله شد`, `افتاد`).
   - Reserve `همچون` strictly for genuine literary similes—never for plain English *as a / like* or idioms (`همچون روزِ روشن` → `مثلِ روز روشن`).
   - Never write literal `بالاتر از همه` (*above all* → `پیش از هر چیز` / `بیش از همه`).
4. **Seven morphosyntactic invariants**: (a) indirect speech keeps original tense (`گفت سرش شلوغ است`); (b) singular verb for inanimate plurals (`سال‌ها گذشت`); (c) resumptive pronouns in `که` clauses (`خانه‌ای که در آن زندگی می‌کرد`); (d) front-load `اگر`/`چون`/`با اینکه`; (e) bare predicate nouns (`معلم است`, never `یک معلم است` or `به‌عنوانِ یک`); (f) drop repetitive `او`/`آنان` and obvious body-part `-ش`, and render *shook head* explicitly as `سرش را به دو طرف تکان داد`; (g) convert `توسطِ` passives to active actor → impersonal 3rd-person plural → agentless `شدن`.

---

## 2. English-Skeleton Cluster Clinic (Before → After Rhythm Calibration)

Absorb this cadence rather than memorizing ban lists:

| Awkward English-Skeleton Persian (NEVER) | Effortless Living Persian (AIM FOR THIS) |
| :--- | :--- |
| در سدهٔ نوزدهم، تداعی‌هایِ این واژه سیاسی و، بالاتر از همه، نژادی بود و ازاین‌رو با تعریفِ سنتیِ یهودیان همچون جامعه‌ای از مؤمنانِ یک دین در تضاد قرار می‌گرفت. | این واژه در سدهٔ نوزدهم بارِ معناییِ سیاسی و پیش از هر چیز نژادی داشت و به همین سبب با تعریفِ سنتیِ یهودیان، یعنی جامعه‌ای از مؤمنانِ یک دین، ناسازگار بود. |
| اما یک پرسش، به‌ویژه، می‌توانست نگهبانان را خبر کند. | اما به‌ویژه یک پرسش بود که می‌توانست نگهبانان را خبر کند. |
| چیزهایی می‌نوشتم که امروز به نظرم پهلو به ابهام می‌زنند و، بی‌پرده بگویم، مایهٔ شرمساری‌اند. | چیزهایی می‌نوشتم که امروز به نظرم مبهم‌اند و اگر بی‌پرده بگویم مایهٔ شرمساری. |
| این «حلقهٔ خویشاوندان» نمادِ جایگاهی بود که یهودیان می‌توانستند در کشورهایی که در آن‌ها به رهایی و برابریِ کاملِ مدنی دست یافته بودند، به آن برسند. | در کشورهایی که یهودیان به رهایی و برابریِ کاملِ مدنی دست یافته بودند، این «حلقهٔ خویشاوندان» نمادِ جایگاهی بود که آنان می‌توانستند به آن برسند. |
| زنی که همچون «مطرودی آگاه» زیست و همچون «انسانی واقعی» از دنیا رفت. | زنی که «مطرودی آگاه» زیست و «انسانی واقعی» از دنیا رفت. |
| «همچون روزِ روشن است که استعمارِ بریتانیا...» | «مثلِ روز روشن است که استعمارِ بریتانیا...» |

---

## 3. Three-Pole Literary Compass & Dialogue Rules

Match the book's `primary_pole` (from `book_profile.json`) and calibrate Chapters 2–N against the book's own approved `exemplars_local.jsonl`:
- **Pole A — Kinetic / Modernist (Daryabandari's *Ragtime*)**: Concrete idioms & atomic verbs (`not without charm` → `آدمِ بی‌نمکی نبود`, `became voluble` → `به حرف افتاد`), impersonal 3rd-person plural (`روی خبرها سرپوش می‌گذاشتند`), crisp enclitics, living spoken Iranian dialogue (`محاوره`) contrasting cleanly with tight literary narration.
- **Pole B — Periodic / Meditative (Sahabi's *Proust*)**: Past-participle absolutes (`هنوز شمع را خاموش نکرده، ...`), chained finite verbs over nominalized `پس از ...نِ` fog, muscular active verbs, `بیش از آنکه X باشد، Y است` over AI-slop `نه X، بلکه Y`.
- **Pole C — Satire / Deadpan Comedy (Daryabandari's *چنین کنند بزرگان*)**: Mock-classical chronicle setup (`باری`, `چنان‌که ملاحظه کردید`) colliding sharply with deadpan conversational drops (`زدند به تیپِ هم`, `خلاصه دردسرتان ندهم`).

**Dialogue & complex-predicate rules**:
- Pre-pose direct speech + colon (`گفت: فردا می‌آیم.`); NEVER put a colon before indirect speech (`گفت فردا می‌آید`); eliminate post-posed tags (`...، گفت.`); never comma-splice crying beats (`با گریه می‌گوید: ...`).
- Never split complex predicates with ezafe + `را` (`من را صدا نمی‌زند`, never `صدایِ من را نمی‌زند`); use `سکس داشتن`, `لبخند زدن`, `بویِ X را حس کردن`, `نگرانِ من است`, `اصلاً نمی‌داند`, and finite subjunctives after `شروع کرد`.
- Match register temperature strictly: never inflate plain English into ceremonial Persian; never drop street slang into serious prose; never pad one crisp English word into an `X و Y` synonym pair (hendiadys); never inject post-posed `اما` calques (`برایِ این یکی اما...`) or LLM-invented `نه X، بلکه Y` / `نیست؛ ...` pivots.

---

## 4. 1:1 Source Fidelity & Locked BMP Orthography

- **Zero omissions & zero unprinted interpolations**: Translate 100% of clauses, hedges (`reportedly` → `بنا بر گزارش‌ها`), and similes; never invent unprinted years, glosses, or facts inside body prose or `«...»` quotes. Preserve printed anomalies without silent repair (flag in `{{FN_FA:...}}` or Endnotes).
- **1:1 Punctuation, units & numerals**: Keep exact 1:1 counts of `—`, `[...]`, `(...)` on the exact source clause; `fa_excl <= en_excl`; keep imperial units (`مایل`, `فوت`) and `book_profile.json` calendar rules (Gregorian in body by default, Shamsi in Endnotes).
- **Locked BMP house orthography**:
  - Zero ASCII `, ; ? % ' " - /` or raw digits/Latin outside `#en[...]`; zero Arabic `ي`/`ك`/`ة` or presentation forms; `«...»` with nested `‹...›`; Persian digits `۰–۹`, `٬`, `٫`; outer ezafe `»ِ`; geminated tashdid (`حقِّ`, `خطِّ`, `ردِّ`, `سدِّ`, `حدِّ`, `کلِّ`, `حلِّ`, `ضدِّ`, `شدّت`); zero `، را` / `— را` / `، —`.
  - Standard ZWNJ: `می‌`/`نمی‌`/`برمی‌`; closed compounds (`اینجا`, `آنجا`, `بی‌آنکه`, `همه‌چیز`, `هیچ‌چیز`, `به‌شدّت`, `به‌سادگی`, `به‌ویژه`, `به‌روشنی`, `به‌درستی`, `به‌خوبی`, `به‌راحتی`, `به‌زودی`); zero kasreh+ZWNJ (`تحت‌الشعاع`, `عزت‌نفس`).
  - Explicit ezafe kasreh (`ِ`) on `Athelas Arabic` print books; selective homograph-only kasreh on modern sans fonts.
  - Let `run_all_gates.py` (which enforces `audit_persian.py --strict --fail-on-warn` + `scan_slop.py` automatically) catch 100% of mechanical calques, ZWNJ drift, and parity errors.
