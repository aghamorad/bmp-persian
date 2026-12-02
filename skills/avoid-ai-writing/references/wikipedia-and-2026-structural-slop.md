# Wikipedia Signs of AI Writing & 2026 Structural Anti-Slop Reference

This reference synthesizes the live 2026 revision of [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (and its cited empirical research) together with the strongest open-source anti-slop skills:

- **Wikipedia:Signs of AI writing** (WikiProject AI Cleanup, 2026 revision) & **[tropes.fyi](https://tropes.fyi/directory)**
- **blader/humanizer v4.0.0** (`a32f24407364`, 2026-11-19) — 26 structural tells ranked strongest-first
- **hardikpandya/stop-slop** (`8da1f030185b`, 2026-03-17) — False agency, narrator-from-a-distance, cut quotables, 50-point rubric
- **0xNyk/unmachined v0.5.1** (`36fb7c210136`, 2026-08-25) — Deterministic Python scanner (`scan_text.py`), cross-output monoculture gate, "never swap one monoculture for another"
- **conorbronsdon/avoid-ai-writing** (`cd5573a185f3`, 2026-11-23) — Context-aware editorial decision cards and fidelity validation

The Human-Spine & Anti-RLHF Contract remains governing: never invent facts, never break quotations/citations, never replace genuine humanities terminology with tech-blog flatness, and never manufacture staccato fragments or fake candor.

---

## 1. Empirical Grounding (Why Lexical Bans Alone Fail)

1. **Structural persistence across rewriting and translation** — Sun et al., *"Idiosyncrasies in Large Language Models"* ([arXiv:2502.12150](https://arxiv.org/abs/2502.12150), ICML 2025): LLM fingerprints live in structural and distributional habits and survive paraphrasing, summarization, and translation into other languages (including Persian). Swapping synonyms while keeping the same syntactic frame still reads as AI slop.
2. **Regression to the statistical mean** — Reinhart et al., *"Do LLMs write like humans? Variation in grammatical and rhetorical styles"* ([PNAS 2025](https://www.pnas.org/doi/10.1073/pnas.2422455122)): instruction-tuned models converge on broadly palatable, smooth, evenly paced prose and erase specific, uneven human choices.
3. **Model-era vocabulary drift** — El Attar, Dönmez, Maurer, and Falenska, *"A Systematic Analysis of Linguistic Features in AI-Generated English Text Detection Across Domains and Models"* ([arXiv:2606.04177](https://arxiv.org/abs/2606.04177), 2026, 30 LLMs), Graphite's *"AI Tells"* (2026), and Wikipedia's 2023–2026 era breakdown:
   - **2023–mid-2024 (GPT-4):** `delve`, `tapestry`, `testament`, `meticulously`, `intricate`, `interplay`, `pivotal`, `crucial`, `vibrant`, `boasts`, `bolstered`, `garner`, `landscape`, `underscore`, `additionally`
   - **Mid-2024–mid-2025 (GPT-4o):** `align with`, `enhance`, `fostering`, `highlighting`, `showcasing`, `enduring`, `pivotal`, `underscore`
   - **Mid-2025–mid-2026 (GPT-5):** `emphasizing`, `enhance`, `highlighting`, `showcasing`, plus notability/media-coverage padding
   - **Mid-2026 onward (GPT-6 / current generation):** `quietly`, `matters`, `clearer`, `dependable`, `echoed`, `foster`, `leverage`, `multifaceted`, `practical`, `prioritize`, `steady`, `universally`, reversed `Y rather than X`, and **anti-dash overcorrection** (dropping all alternate punctuation in favor of flat, uniform 8–20 word period-comma sentences).
4. **Overcompensation for "good writing"** — Sam Kriss, *"Why Does A.I. Write Like … That?"* (*The New York Times Magazine*, Dec 2025) and *The Economist*, *"How to Spot AI Writing"* (July 2026): models imitate subtlety by calling things `quietly` or `profound`, imitate drama with constant antithesis (`not X, but Y`), and end paragraphs with manufactured mic-drop verdicts.
5. **What humans actually write (Wikipedia:Signs of human writing):** simple `is`/`are`/`has` verbs; ordinary hedges (`perhaps`, `tends to`, `very`) where warranted; genuine specific detail instead of vague significance; uneven sentence and paragraph lengths; willingness to repeat a plain noun rather than cycling synonyms.

---

## 2. Ranked Structural Tells (Strongest First — Act Immediately)

### Group A: Staging Instead of Stating (Highest Priority)

1. **Negative Parallelisms (`Not X, but Y` in every form and language — including semicolon-disguised pivots)**
   - **English:** `not just X, but Y`; `not only X, but also Y`; `not merely X, it's Y`; `it's not X—it's Y`; **semicolon negation-then-pivot** (`Shoppers do not passively swallow X; they build Y`, `Garments never float on empty hangers; they move on...`, `There are no quizzes; each short assignment...`); `rather than X, Y`; reversed `Y rather than X`; `instead of X, Y`; split across sentences (`This does not mean X. It means Y.` / `Extra words never make a paper deeper. They bury...`); clipped negative tail (`..., no guessing`).
   - **Persian (Farsi):** `نه X، بلکه Y`; `نه فقط/تنها X، بلکه Y`; `فقط X نیست؛ Y است`; `صرفاً X نیست؛ ...`; `نه X ... و نه Y ...`; **semicolon & negative-imperative pivots** (`کتاب‌های سنگین نظریه را حفظ نمی‌کنیم؛ از نظریه برای دیدن دقیق‌تر کمک می‌گیریم`, `گزارش‌هایی خنثی نبودند؛ ابزاری بودند`, `صدای واحد ندارد؛ ...`, `به ظاهر عکس بسنده نکنید؛ ...`, `تغییر مد را به آن دهه نسبت ندهید؛ ...`); overuse of `به‌جایِ X، Y`.
   - **Fix:** State Y directly — and watch for the sneaky LLM habit of deleting `but`/`بلکه` and swapping in a semicolon (`;` / `؛`), which leaves the exact same `Not X, but Y` cadence intact! Keep a contrast only when the negative half corrects a genuine misconception the reader actually holds or when both halves carry substantive scholarly argument.

2. **One-Line Verdict Closers, Mic-Drop Beats & Dramatic Fragments**
   - **Watch for:** Short punchy closing verdicts appended after a concrete point has already landed (`Good fashion research refuses that trap.`, `That distinction matters.`, `Read that again.`, `This shows the importance of...`, `Ultimately, this reminds us...`), or rows of clipped fragments (`No nostalgia. No shortcuts.`).
   - **Fix:** Cut the verdict sentence and end on the concrete fact, example, or mechanism.

3. **Faux-Aphorisms & Sayings That Sound Deep**
   - **English:** `at its core`, `the real question is`, `what really matters`, `X becomes a trap`, `X is not a tool but a mirror`, `the language of`, `the currency of`, `the architecture of`, `demystifies`, `unmasks`, `hidden logic`.
   - **Persian:** `هالهٔ ابهام را کنار می‌زند`, `به میدانِ کشمکش بدل می‌شود`, `در عمقِ`, `لایه‌هایِ پنهان`, `پرده برمی‌دارد`, `در دلِ ...`, `بایگانیِ زنده`, `موتورِ ...`.
   - **Fix:** Replace the aphorism with the actual mechanism or claim.

4. **Staged Run-Ups, Throat-Clearing & Strawman Dismissals**
   - **Watch for:** `Let's dive in`, `Let's unpack`, `Here's what you need to know`, `the hard part is`, `This isn't mainly about`, `A tempting approach would be`, `You might think... but`, `It would be easy to just...`.
   - **Fix:** Delete the runway and start on the subject.

### Group B: Rhythm & Syntax by Rule

5. **Em-Dash & En-Dash Prose Splices**
   - **Rule:** Target **zero** em dashes (`—`) and spaced en dashes (` – `) as mid-sentence splices in original English and Persian prose (keep en dashes strictly for numeric/date/page ranges like `1970–1980` or `pp. 1–4`, and preserve dashes inside verbatim published quotes or structural header separators where required).
   - **Fix:** Choose the exact syntactic relation: comma, period (two sentences), colon, semicolon, or parentheses. Do not overcorrect into flat 10-word staccato sentences.

6. **Forced Triads (`A, B, and C` / `A، B و C`)**
   - **Watch for:** Compulsive three-item adjective strings, three-noun lists (`time, place, and real people`; `labor, media rules, and pricing chains`; `جنسیت، آسایشِ تن و اقتدارِ عمومی`), and three-clause parallelisms in nearly every paragraph.
   - **Fix:** Keep three items only when the source or concept genuinely has three distinct parts (e.g., Mida & Kim's Observation/Reflection/Interpretation). Otherwise cut to two specific items, four when real, or unpack one concrete example cleanly.

7. **False Agency & Personification of Abstractions**
   - **Watch for:** Inanimate concepts, books, methods, or data performing human actions (`Good fashion research refuses...`, `Applying X sharpens...`, `The book steps away from...`, `The data reveals a compelling story`, `The complaint becomes a fix`).
   - **Fix:** Name the human actor (`Jenss argues`, `researchers compare`, `you measure`, `students test`) whenever doing so makes the sentence clearer and more direct.

8. **Shallow Trailing `-ing` Participial Tails (and Persian `؛ مصداقی روشن از...` / `و بدین‌سان...`)**
   - **Watch for:** `, highlighting...`, `, underscoring...`, `, emphasizing...`, `, reflecting...`, `, symbolizing...`, `, showcasing...`, `, making it tricky...`, `, reminding us that...`.
   - **Fix:** Cut the inflated commentary or turn a real consequence into a direct main clause.

9. **Copula Avoidance (`is` / `are` / `has` Dodge)**
   - **Watch for:** `serves as`, `stands as`, `functions as`, `operates as`, `marks`, `represents`, `boasts`, `features`, `offers` where `is`, `are`, or `has` is exact.
   - **Fix:** Restore `is`, `are`, `has`, or a concrete action verb (`prints`, `shows`, `lists`, `pays`).

10. **False Ranges (`From X to Y`) & Sweeping Absolutes**
    - **Watch for:** Rhetorical `from [broad category] to [broad category]` sweeps (`from classic commercials, films, museum objects, and newsreels to youth subcultures and contemporary fashion brands`) and lazy extremes (`every`, `always`, `never`, `nobody`).
    - **Fix:** Name two or three real examples directly; replace vague absolutes with accurate scope.

### Group C: Formatting & Cross-Output Monoculture (Critical for Multi-Section Books & Courses)

11. **Bold-Colon Vertical List Fatigue**
    - When every bullet in a 30+ section handbook opens with a theatrical bold mini-headline (`**Beware Eurocentric binaries (modus vs. active shaping):** ...`), the entire book reads like an LLM outline.
    - **Fix:** Where scannable textbook anchors help students, keep labels short, plain, and factual (2–5 words, no slogans or colons-plus-parenthetical-subtitles), OR open directly with the plain sentence and bold only the exact technical term being defined. Never restate the bold label in the sentence right after it.

12. **Cross-Section Opener & Cadence Monoculture (`0xNyk/unmachined` Batch Rule)**
    - Even if individual paragraphs look acceptable alone, scanning a full book or syllabus reveals AI monoculture when 30 of 36 sections open with the same syntactic pattern (`[Author] demystifies / shows / argues that...`, `Rather than treating X as Y...`, `When you...`).
    - **Fix:** Vary openings across consecutive sections: start one with a historical fact or garment, the next with a scholar's question, the next with a specific distinction, the next with a concrete classroom problem. Vary sentence lengths naturally (avoid 3+ identical-length sentences in a row AND avoid choppy staccato overcorrection).

13. **Cut Quotables & Sales Adjectives**
    - Rewrite sentences that sound like prefab pull-quotes or brochure copy (`lively`, `vibrant`, `rich`, `profound`, `powerful`, `groundbreaking`, `stunning`, `game-changing`, `fashion's magic`, `compelling`, `quietly`).

---

## 3. Persian (Farsi) Structural AI-Slop Checklist

Lexical calque cleanup (`به‌مثابه`, `توسط`, `صورت گرفت`, `می‌باشد`) is necessary but **insufficient**. Always audit Persian prose for structural LLM patterns too:

| Structural Tell in Persian | Typical Slop Shape | Natural Persian Fix |
|---|---|---|
| **Negative parallelism (including semicolon-disguised & negative-imperative pivots)** | `نه X ... و نه Y ...؛ بلکه Z` / `فقط X نیست؛ Y است` / `کتاب‌های سنگین نظریه را حفظ نمی‌کنیم؛ از نظریه برای دیدن دقیق‌تر کمک می‌گیریم` / `گزارش‌هایی خنثی نبودند؛ ابزاری بودند...` / `به ظاهر عکس بسنده نکنید؛ ...` / `لباس را امر سطحی نشمارید؛ ...` | **Critical LLM blind spot:** Deleting `نه ... بلکه` often causes models to keep the exact same `Not X, but Y` staging behind a semicolon (`؛`). Delete the negated foil and state the affirmative claim directly (`در این هشت هفته نظریه را در کارِ عملی به کار می‌بندیم تا دقیق‌تر ببینیم...`). |
| **Compulsive Persian triads** | `زنده، مکان‌مند و گره‌خورده` / `جنسیت، آسایشِ تن و اقتدارِ عمومی` in every paragraph | Keep 1–2 concrete nouns or unpack the actual mechanism; keep 3 only when the source has 3 real items. |
| **Theatrical aphorisms** | `هالهٔ ابهام را کنار می‌زند`, `به میدانِ کشمکش بدل می‌شود`, `پرده برمی‌دارد`, `لایه‌هایِ پنهان` | Plain, grounded Ashouri/Sahabi prose (`نشان می‌دهد پژوهشِ مد در عمل چطور پیش می‌رود`, `در خیابان و دادگاهِ ۱۹۳۸ لس‌آنجلس محلِ بحث دربارهٔ پوششِ زنان شد`). |
| **Trailing explanatory tail** | `؛ مصداقی روشن از همان...` / `و بدین‌سان نشان می‌دهد که...` | End on the concrete event or integrate the link into one clean clause. |
| **Overused contrast adverbs** | `در واقع`, `در حقیقت`, `به بیانِ دیگر`, `نکتهٔ کلیدی این است که` | Cut throat-clearing; state the claim directly. |
| **Cross-entry monoculture** | Every reading opening with `[نویسنده] نشان می‌دهد که...` or `بسیاری تصور می‌کنند... اما...` | Vary openers naturally across chapters: object first, historical date first, student problem first, or direct claim. |

---

## 4. Mandatory Deterministic Pre-Ship Check

Run the zero-dependency bilingual scanner before delivering edited English or Persian prose:

```bash
python3 ../avoid-ai-writing/scripts/scan_slop.py <file_or_dir> --lang auto --context academic
```

Then run a cold read-aloud check and apply the 5-dimension `stop-slop` rubric (Directness, Rhythm, Trust, Authenticity, Density — each 1–10; revise if <35/50 or if consecutive sections repeat the same template). Remember: **never invent facts, alter quotes, or trade AI slop for choppy staccato anti-slop.**
