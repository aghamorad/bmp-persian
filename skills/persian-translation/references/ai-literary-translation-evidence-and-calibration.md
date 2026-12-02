# AI Literary Translation — Evidence Hierarchy, Empirical Calibration & Publishing Governance

This reference synthesizes the **AI Literary Translation — Research & Discussion Source Pack** (compiled 12 November 2026) and the empirical lessons discovered when applying it to real-world English-to-Persian literary and historical book translations.

---

## 1. Mandatory Evidentiary Hierarchy

Never treat all commentary on AI literary translation as equal. Weigh every claim, rule, and workflow hypothesis strictly according to its evidentiary tier:

| Tier | Evidentiary Source Class | Role in Translation & Editorial Practice | Methodological Boundary / Guardrail |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Supreme)** | **Primary Source Text & Authorized Editions** (the actual words, syntax, punctuation, facsimiles, and archival apparatus of the source work) | Governs all adequacy, voice, punctuation, and structural decisions. | Never override the author's actual text, deliberate syntactic irregularity, or authentic punctuation with a generic stylistic rule. |
| **Tier 2** | **Peer-Reviewed Empirical Research** ([Ferstler et al., EMNLP Findings 2026](https://aclanthology.org/2026.findings-emnlp.2138/); [Zhang, Zhao & Eger, NAACL 2025](https://aclanthology.org/2025.naacl-long.548/); [Tan et al., ACL 2026](https://aclanthology.org/2026.acl-long.268/); [Zhang & Bhattacharjee, EMNLP Findings 2026](https://aclanthology.org/2026.findings-emnlp.512/); [Rezaeimanesh et al., NAACL 2025](https://aclanthology.org/2025.naacl-long.405/)) | Establishes tested failure modes (fluency-masking of omissions, voice collapse, connotation flattening, hedging erasure, metric misranking, idiom context dependence). | Respect language-pair boundaries: findings tested on Chinese→English (`Danmei-EPV`) or European languages→English (`Ferstler et al.`) must be empirically verified before assuming identical behavior in English→Persian, whereas `PersianIdioms` ([Rezaeimanesh et al., 2025](https://aclanthology.org/2025.naacl-long.405/)) is directly tested on English↔Persian. |
| **Tier 3** | **Practitioner Workflow Discussions** ([r/machinetranslation](https://www.reddit.com/r/machinetranslation/comments/1w54jbe/); [r/WritingWithAI](https://www.reddit.com/r/WritingWithAI/comments/1x401r8/); [r/ClaudeAI](https://www.reddit.com/r/ClaudeAI/comments/1x78ld0/); [r/TranslationStudies](https://www.reddit.com/r/TranslationStudies/comments/1g0d5sx/)) | Generates practical workflow architectures (persistent contextual glossaries, separate bilingual vs. monolingual passes, diagnostic error tables instead of silent rewrites). | Treat anecdotal model rankings ("Model X is better than Model Y at prose") as unverified personal impressions, never as general scientific fact. Test workflows against actual manuscript blocks. |
| **Tier 4** | **Professional Ethics & Institutional Policies** ([FIT AI Ethics Report 2026](https://www.iti.org.uk/resource/fit-ethics-of-ai-in-translation-and-interpreting.html); [ITI Summary](https://www.iti.org.uk/resource/fit-publishes-report-on-the-ethics-of-ai.html); [PEN America 2026](https://pen.org/report/fairness-in-publishing/); [Publishers Weekly Sept 2026](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101221-lost-in-translation.html); [Lund University](https://www.staff.lu.se/ai-transparency); [UPenn Press](https://www.pennpress.org/about/for-authors/policy-on-the-use-of-artificial-intelligence/); [Authors Guild Consumer AI Statement](https://authorsguild.org/news/use-of-ai-in-publishing-and-new-model-contract-clause/); [Authors Guild Model Clauses](https://authorsguild.org/advocacy/artificial-intelligence/ai-model-clauses/); [Society of Authors Survey 2024](https://societyofauthors.org/2024/04/11/soa-survey-reveals-a-third-of-translators-and-quarter-of-illustrators-losing-work-to-ai/)) | Governs manuscript privacy, human accountability, attribution, and publisher-specific disclosure options. | Distinguish ethical recommendations and institution-specific policies (e.g., Lund University's internal communication guidance or UPenn Press's ban on AI-generated translations) from universal law or a publisher's own house attribution rules. |
| **Tier 5** | **Statutory Copyright & Treaty Law** ([Iran Copyright Act of 1970, Art. 22 (WIPO Lex)](https://www.wipo.int/wipolex/en/legislation/details/7708); [Karim Emami, *Encyclopaedia Iranica*, "COPYRIGHT"](https://www.iranicaonline.org/articles/copyright/)) | Governs territorial rights clearance and publication readiness audits. | Never conflate Iran's domestic first-publication rule (Art. 22 of the 1970 Act / 1973 Translation Act) with international copyright clearance in Berne Convention or UCC jurisdictions. |

---

## 2. Calibrated Lessons from Peer-Reviewed Research (Section A)

### 2.1 Reader Preference, LLM-as-a-Judge Bias & the Em-Dash Folk-Heuristic Fallacy
- **Source**: [Ferstler et al., *AI translation of literary texts is ‘fine’, but readers still prefer human translations*, EMNLP Findings 2026](https://aclanthology.org/2026.findings-emnlp.2138/) ([PDF](https://aclanthology.org/2026.findings-emnlp.2138.pdf)).
- **Tested Findings**:
  1. In blinded evaluations (`N=36` habitual fiction readers across 36 literary passages from French, German, Japanese, Polish, Russian, and Spanish into English, `648` ratings), published human translations outperformed both `Claude-3.5-Sonnet` and `GPT-4o` on overall preference, stylistic quality, and idiomatic naturalness (`p < .001`).
  2. **Automated Metric Failure**: `G-Eval` (`GPT-4o` as judge) systematically misranked `Claude-3.5-Sonnet` (`4.29`) and `GPT-4o` (`4.27`) above published human literary translations (`3.88`)—demonstrating that automated LLM evaluators reward homogenized surface smoothness over authentic literary texture.
  3. **The Em-Dash Folk-Heuristic Fallacy**: Qualitative reader feedback showed readers trying to guess AI authorship using folk heuristics (especially em-dashes), yet blind identification accuracy was near chance (`p = .30`) and em-dashes appeared frequently in the published human translations themselves.
- **Calibration Rule for Our Skills**:
  - Never rely on an ungrounded "fluency score" from an LLM judge to certify a literary translation.
  - **Stop treating em-dashes (`—`) as an automatic "AI tell" in translations**: In original Persian writing, avoid inventing em-dashes where Persian punctuation uses commas or semicolons; in **translations**, however, source punctuation governs. Stripping authentic source dashes (`—` or spaced British en-dashes ` – `) damages authorial rhythm and—as proven empirically in our *Redwood* audit—causes sub-clause omissions.

### 2.2 Context Window Granularity & Human Evaluation Design
- **Source**: [Zhang, Zhao & Eger, *How Good Are LLMs for Literary Translation, Really? Literary Translation Evaluation with Humans and LLMs*, NAACL 2025](https://aclanthology.org/2025.naacl-long.548/) ([PDF](https://aclanthology.org/2025.naacl-long.548.pdf)).
- **Tested Findings**:
  1. Across 18 language pairs (`N=199` instances), **paragraph-level and document-context prompting** substantially outperforms sentence-by-sentence translation in human evaluations, reducing literal calques and discourse incoherence.
  2. Standard reference-free neural metrics (`MetricX-XXL`, `CometKiwi-XXL`) correlate poorly with human literary preference (`< 0.30` Kendall's tau) because they penalize creative, contextually faithful shifts in syntax and register.
- **Calibration Rule for Our Skills**:
  - Always translate and audit literary prose with surrounding paragraph and chapter context visible, while maintaining exact `1:1` `[Block_ID]` structural alignment so no block is merged or lost.

### 2.3 Why Unchecked Refinement Passes Mask Omissions with Fluency
- **Source**: [Tan et al., *What Does LLM Refinement Actually Improve? A Systematic Study on Document-Level Literary Translation*, ACL 2026](https://aclanthology.org/2026.acl-long.268/).
- **Tested Findings**:
  1. Multi-step and multi-agent LLM refinement workflows yield large gains in **target-language surface fluency** while producing minimal or negative net gains in **semantic adequacy/fidelity**.
  2. During refinement, models resolve awkward phrasing by smoothing over difficult clauses, either **omitting parenthetical qualifications** or introducing **hallucinated elaborations (`+65%`)** that read seamlessly in the target language.
- **Empirical Proof from Our *Redwood* Audit**:
  - When Pass 1 (`ERR-002`) stripped 99 em-dashes across *Redwood*, 6 parenthetical sub-clauses enclosed in British spaced en-dashes (` – ... – `) in Chapters 4, 7, 13, 16, and 23 (`[04_CH04_PDF063_P003]`, `[07_CH07_PDF106_P001]`, `[13_CH13_PDF187_P001]`, `[16_CH16_PDF223_P008]`, `[16_CH16_PDF229_P004]`, `[23_CH23_PDF307_P003]`) were dropped along with their dashes. Because the remaining Persian sentences were 100% grammatically fluent (`«ایران مهره‌ای حیاتی در ”بازیِ بزرگ“ بود.` instead of `«ایران مهره‌ای حیاتی — اگر نگوییم مهرهٔ کلیدی — در ”بازیِ بزرگ“ بود.`), monolingual Persian reading never flagged them!
- **Calibration Rule for Our Skills (Mandatory Paired-Dash & Sub-Clause Parity Gate)**:
  - Never run a target-only fluency polish without a subsequent **bilingual clause-and-punctuation parity check**.
  - Specifically audit every source block containing paired dashes (` – ... – ` or `—...—`) or parentheses `(...)` to verify that the enclosed sub-clause was translated in full and not smoothed out of existence.

### 2.4 Author-Stigmatising Hazards: Voice Collapse, Connotation Flattening, Hedging Erasure & Prompt Residue
- **Source**: [Zhang & Bhattacharjee, *Author-Stigmatising Hazards in LLM-Generated Literary Translation: Evaluation and Mitigation through Danmei-EPV*, EMNLP Findings 2026](https://aclanthology.org/2026.findings-emnlp.512/) ([PDF](https://aclanthology.org/2026.findings-emnlp.512.pdf)).
- **Tested Findings (Chinese→English `Danmei-EPV` corpus, `2,140` instances)**:
  1. **Voice Collapse**: Distinct character sociolects, narrative focalization, and ironic distance collapse into a uniform, polite "standard LLM narrator" register.
  2. **Connotation Flattening**: Culturally situated metaphors, double entendres, allusion, and somatic/affective imagery are reduced to literal or clinical abstractions.
  3. **Hedging & Modal Erasure**: Epistemic modals, deliberate hesitation, unfinished clauses, and rhetorical silence are stripped or made artificially emphatic (`– if not the key piece –` dropped in *Redwood* `[04_CH04_PDF063_P003]` is a classic hedging erasure).
  4. **Rhetorical-Silence Prompting (`RSP`) & Prompt-Residue Hazard**: Explicit negative constraints instructing the model to preserve understatement and ambiguity reduce these hazards by `26.4%`, **but** cause a `2.83%` rate of literal prompt-tag leakage (e.g., outputting `[Silence Retained]` in the manuscript text).
- **Calibration Rule for Our Skills**:
  - Audit every literary translation against the **Three Author-Stigmatising Hazards** (**Voice Collapse**, **Connotation Flattening**, **Hedging Erasure**).
  - Run a mandatory **Zero Prompt/Tag Residue Gate** across all compiled deliverables (`PDF`, `DOCX`, `EPUB`) to verify that internal scaffolding tags (`{{FN_FA:...}}`, `[Silence Retained]`, `[Block_ID]`, `@@TOKEN@@`) never leak into reader-facing text.

### 2.5 English↔Persian Idiom Translation: Context Dependence & Accuracy vs. Fluency Separation
- **Source**: [Rezaeimanesh, Hosseini & Yaghoobzadeh, *Large Language Models for Persian-English Idiom Translation*, NAACL 2025](https://aclanthology.org/2025.naacl-long.405/) ([PDF](https://aclanthology.org/2025.naacl-long.405.pdf)).
- **Tested Findings (`PersianIdioms` dataset, `2,300` parallel pairs)**:
  1. **Context Window Impact**: Providing surrounding sentence context improves EN↔FA idiom translation accuracy by **`+19%` to `+36%`** across models (`GPT-4o` reaches `90.2%` on EN→FA and `Claude-3.5-Sonnet` reaches `91.4%` on FA→EN in context, vs. `~65–72%` in isolation).
  2. **Separate Idiom Accuracy from Surface Fluency**: A model frequently produces a grammatically fluent Persian sentence that either mistranslates the English idiom literally or substitutes a Persian idiom from the wrong socio-stylistic register.
  3. **Prompting & Few-Shot Caution**: Naive few-shot or rigid dictionary injection can degrade idiom translation on frontier models if it forces a fixed idiom equivalent regardless of register and context.
- **Empirical Proof from Our *Redwood* Audit**:
  - In *Redwood*, English idioms in formal third-person historical narrative (`Kuzichkin only twigged later`, `Hart stood out`, `forced REDWOOD's hand`) were initially rendered with fluent but jarring low-register Tehrani street slang (`دوزاری‌اش افتاد`, `تابلو بود`, `دستِ ردوود را در پوستِ گردو گذاشته است`). Separating **Idiom Register Accuracy** from **Fluency** caught and repaired all three (`پی برد`, `به شدت انگشت‌نما بود`, `ردوود را در تنگنا قرار داده و ناگزیر به اقدام کرده است`).

---

## 3. Calibrated Workflow Architecture from Practitioner Discussions (Section B)

Synthesizing tested ideas from [r/machinetranslation](https://www.reddit.com/r/machinetranslation/comments/1w54jbe/), [r/WritingWithAI](https://www.reddit.com/r/WritingWithAI/comments/1x401r8/), [r/ClaudeAI](https://www.reddit.com/r/ClaudeAI/comments/1x78ld0/), and [r/TranslationStudies](https://www.reddit.com/r/TranslationStudies/comments/1g0d5sx/):

1. **Contextual Decision Glossary (Not a Blanket Replacement Dictionary)**:
   - Every project `Master Glossary.md` must record **contextual rules and exceptions** alongside locked terms: when a term is a codename vs. an ordinary noun (`REDWOOD` in small caps vs. redwood trees), when an acronym belongs in a footnote vs. spoken dialogue, and which register a recurring idiom belongs to.
2. **Strict Separation of Bilingual Fidelity Audit vs. Monolingual Persian Literary Review**:
   - **Pass A — Bilingual Fidelity & Clause-Parity Audit**: Compare source block against target block `1:1`. Check only for omissions (including paired-dash and parenthetical sub-clauses), additions, negation flips, calendar/numeral fidelity, hedging preservation, and terminology accuracy.
   - **Pass B — Monolingual Persian Literary & Anti-Calque Review**: Read the Persian prose *without* looking at the English source to detect translationese syntax (`گرته‌برداری`), stacked prepositional phrases, verb-distance bloat, and register clashes (`دوزاری افتادن` in formal historical narrative).
   - **Pass C — Human/Lead-Editor Adjudication**: Whenever a Pass B fluency suggestion conflicts with Pass A source fidelity (or with the author's deliberate stylistic dissonance, as in Ishmael Reed's *Mumbo Jumbo*), Pass A / Tier 1 source authority wins unless explicitly adjudicated by the author.
3. **Diagnostic Error Reporting Over Silent Rewrites**:
   - When auditing an existing translation, log every finding in `Error Register.csv` with explicit fields:
     `Error_ID, Category, Severity, Location (Block_ID), Source_Span, Target_Span_Before, Target_Span_After, Issue_Description_and_Resolution, Status`
   - Strictly separate **demonstrable errors** (omissions, mistranslations, homophone slips like `درجه‌ای` for `دُرجی`, broken footnote bindings, out-of-sync production files) from **artistic/stylistic trade-offs**.
4. **Canonical Source-to-Export Synchronization Check**:
   - Never edit `Editorial Archive/Chapter Drafts/*.md` without immediately running the deterministic build pipeline to update the Master Markdown, Typst source (`*.typ`), `Print Interior.pdf`, `Clean.docx`, `Ebook.epub`, `SHA256SUMS.txt`, and `CURRENT_MANUSCRIPT.json`, and verifying that `0` pre-revision strings remain in the compiled outputs.

---

## 4. Professional Ethics, Attribution & Manuscript Privacy (Section C)

Grounded in the [FIT AI Ethics Report (ITI 2026)](https://www.iti.org.uk/resource/fit-ethics-of-ai-in-translation-and-interpreting.html) ([Summary](https://www.iti.org.uk/resource/fit-publishes-report-on-the-ethics-of-ai.html)), [PEN America *Fairness in Publishing* (2026)](https://pen.org/report/fairness-in-publishing/), [Publishers Weekly (Sept 2026)](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101221-lost-in-translation.html), [Lund University AI Transparency](https://www.staff.lu.se/ai-transparency), [UPenn Press AI Policy](https://www.pennpress.org/about/for-authors/policy-on-the-use-of-artificial-intelligence/), [Authors Guild Consumer AI Statement (April 2026)](https://authorsguild.org/news/use-of-ai-in-publishing-and-new-model-contract-clause/), [Authors Guild AI Model Contract Clauses](https://authorsguild.org/advocacy/artificial-intelligence/ai-model-clauses/), and [Society of Authors Survey (April 2024)](https://societyofauthors.org/2024/04/11/soa-survey-reveals-a-third-of-translators-and-quarter-of-illustrators-losing-work-to-ai/):

1. **Human Accountability & Editorial Authority**:
   - AI tools assist with drafting, alignment, and forensic checking, but final accountability for accuracy, historical apparatus, and literary voice rests with the human translator/editor ([FIT 2026](https://www.iti.org.uk/resource/fit-ethics-of-ai-in-translation-and-interpreting.html)). Never fabricate citations, archival shelfmarks, or fidelity claims.
2. **Manuscript Confidentiality & Data Retention**:
   - Unpublished manuscripts, copyrighted scans, and private archival materials must be processed locally or under zero-training/zero-retention protections ([Authors Guild April 2026](https://authorsguild.org/news/use-of-ai-in-publishing-and-new-model-contract-clause/)). Never upload unpublished manuscripts to third-party public web services without explicit authorization.
3. **Distinguishing Publisher/Institutional Policies from Universal Law**:
   - University communication rules ([Lund University](https://www.staff.lu.se/ai-transparency)), academic press submission rules ([UPenn Press](https://www.pennpress.org/about/for-authors/policy-on-the-use-of-artificial-intelligence/)), and trade union model contract clauses ([Authors Guild](https://authorsguild.org/advocacy/artificial-intelligence/ai-model-clauses/); [PEN America](https://pen.org/report/fairness-in-publishing/)) are binding **only when incorporated into a specific publishing contract or institutional submission**. For independent editions, follow the publisher's explicit attribution policy for each book.

---

## 5. Iran-Specific Copyright & International Rights Context (Section D)

Grounded in the [Iran Act on Protection of Authors, Composers and Artists Rights of 1970 (WIPO Lex)](https://www.wipo.int/wipolex/en/legislation/details/7708) and [Karim Emami, *Encyclopaedia Iranica*, "COPYRIGHT"](https://www.iranicaonline.org/articles/copyright/):

1. **Domestic Iranian Statutory Rule (Article 22 of the 1970 Act & the 1973 Translation Act)**:
   - Under **Article 22** of Iran's **Act on Protection of Authors, Composers and Artists Rights** (enacted 11 January 1970 / ۲۲ دی ۱۳۴۸) and the **Act on Translation and Reproduction of Books, Periodicals and Audio Works** (enacted 26 December 1973 / ۵ دی ۱۳۵۲), financial copyright protection inside Iran applies to works printed or published for the first time in Iran, and Iran is not a party to the **Berne Convention for the Protection of Literary and Artistic Works** or the **Universal Copyright Convention (UCC)**.
2. **Mandatory Jurisdictional Distinction in `Publication Readiness Audit.md` (Gate 5)**:
   - Never infer from Article 22 of the 1970 Iranian Act that a foreign contemporary work is "public domain" or "rights-free" internationally.
   - Every publication-readiness audit for a translated work must explicitly distinguish:
     - **Domestic Iranian Territorial Scope**: Statutory treatment under the 1970/1973 Iranian Acts within Iran.
     - **International / Berne / UCC Territorial Scope**: Commercial distribution, print-on-demand, or digital sale in Berne Convention jurisdictions (Canada, UK, EU, US, etc.), where underlying foreign copyright and translation rights remain protected unless licensed or expired in the country of distribution.

---

## 6. Empirical Anti-Calque Taxonomy from the *Redwood* Monolingual Flow Audit

A translation must be 100% faithful to the author's meaning, tone, punctuation, and substance while reading as if originally conceived in Persian (`بویِ ترجمه ندهد`). Our 90-point monolingual flow audit of *Redwood* established five high-frequency translationese patterns that must be systematically eliminated in every English→Persian literary and historical translation:

1. **`توسطِ` Passive Calques (`مجهول‌سازی با «توسطِ»`)**:
   - Convert passive *"by X"* clauses (`توسطِ اشتازی جذب شد`, `توسطِ ساواک دستگیر شد`, `اطلاعاتِ ارائه‌شده توسطِ کوزیچکین`, `فهرستِ تهیه‌شده توسطِ سیا`) into active Persian syntax (`اشتازی جذبش کرد`, `ساواک دستگیرش کرد`, `اطلاعاتی که کوزیچکین داده بود`, `فهرستی که سیا تهیه کرده بود`).
2. **Literal Metaphor & Idiom Calques**:
   - Never translate English dead or domain-specific metaphors word-for-word when the literal image is absurd or unidiomatic in Persian:
     - `flying solo` -> `دست‌تنها کار می‌کرد` (not `تک‌نفره پرواز می‌کرد`)
     - `tone-deaf` -> `بی‌توجه به حساسیت‌هایِ جامعه` (not `ناشنوا`)
     - `put out diplomatic feelers` -> `گام‌هایِ دیپلماتیکِ محتاطانه‌ای برایِ محک زدنِ زمینهٔ رابطه برداشت` (not `شاخک‌هایِ دیپلماتیکِ خود را دراز کرد`)
     - `hardly held water` -> `از بیخ‌وبن سست و بی‌چفت‌وبست بود` (not `آبکش بود`)
     - metaphorical `seal` (`bond was sealed` / `seal the fate`) -> `پیوندِ ما محکم و مسجل شد` / `سرنوشتِ شومِ آنان را رقم زد` (not `مهروموم شد`, which is physical wax/lead sealing)
     - `dealt him terrible cards` -> `روزگار قرعهٔ سخت و شومی به نامش زده بود` (not `ورق‌هایِ هولناکی به او داده بود`)
     - `evaporated in a sea of blood` -> `در دریایی از خون غرق شد و از میان رفت` (not `در دریایی از خون بخار شد`)
     - `blab` (under interrogation) -> `لب باز کند و همه چیز را لو بدهد` (not `سفرهٔ دلش را باز کند`)
3. **Inanimate Temporal Subject Calques (`فاعلِ زمانیِ بی‌جان`)**:
   - Convert *"December saw..."* / *"The preceding weeks had seen..."* from `ماهِ دسامبر شاهدِ ... بود` into natural Persian temporal adverbials (`در ماهِ دسامبر ... به راه افتاد` / `در هفته‌هایِ پیش از آن ... اوج گرفته بود`).
4. **Verbal Calques of `impress`, `experience`, `enjoy`, and `موردِ ... قرار گرفتن`**:
   - Replace `تحتِ تأثیر قرار گرفت` (`was impressed`) with `به وجد آمد` / `به تحسین افتاد` / `به دلش نشست`; `برایِ تحتِ تأثیر قرار دادنِ دوست‌دخترها` with `برایِ خودنمایی پیشِ دوست‌دخترها`; `تجربه کردن` with `دچار شدن` / `چشیدن` / `از سر گذراندن`; `از دید برخوردار بود` with `اشراف و دیدِ باز داشت`; and `موردِ معاینه / استقبال قرار گرفت` with active Persian verbs.
5. **Conversational vs. Clerical Register in Enumerations**:
   - In modern English dialogue and narrative, render `and so on` / `and so forth` as `و از این قبیل` / `و چیزهایی از این دست` / `و الی آخر`, avoiding archaic clerical `و قس علی هذا`.
