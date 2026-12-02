# Peer-Reviewed Stylometry, Pangram & Deep AI-Slop Research (2024–2026)

This companion reference synthesizes peer-reviewed NLP, computational linguistics, cognitive science, and stylometry research explaining **why** frontier detectors like Pangram (95–99% accuracy) and experienced human readers (99.7% accuracy in Russell et al., ACL 2025) still recognize LLM prose even after word lists and em dashes are cleaned, and **how to write prose that avoids those deep structural pathologies** without sacrificing craft or authorial voice.

---

## 1. Why Pangram (95–99%) & Expert Humans Catch "Cleaned" AI Text

### Pangram Labs: Synthetic Mirrors & Multi-Head Stylometry (2024–2026)
- **Sources:** Bradley Emi & Max Spero, *"Technical Report on the Pangram AI-Generated Text Classifier"* (`arXiv:2402.14873`, 2024); Pangram 3 (late 2025) & Pangram 4 / 4.1 (2026) model cards; independent University of Chicago / Becker Friedman Institute and University of Maryland (ACL) evaluations.
- **Why it beats older detectors:** Traditional zero-shot detectors relied on crude perplexity or sentence-length burstiness and broke easily on edited text. Pangram trains transformer classifiers on **synthetic mirrors** (real human texts paired with frontier LLM rewrites matched strictly for *same topic, length, and tone*) plus hard-negative mining and adversarial "humanizer" outputs.
- **What this proves for craft:** Because synthetic mirrors eliminate topic and length shortcuts, Pangram isolates **joint grammatical, syntactic, and discourse-level distributions** that survive surface synonym swapping and automated "humanizers." Scrubbing buzzwords alone never removes the underlying machine skeleton.

### Expert Human Detectors Beat Automated Tools Even After Paraphrasing
- **Source:** Jenna Russell, Marzena Karpinska & Mohit Iyyer, *"People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text"* (**ACL 2025**).
- **Key finding:** A majority vote of five frequent LLM users classified **299/300 (99.7%)** articles correctly across GPT-4o, Claude 3.5 Sonnet, and o1-Pro, outperforming commercial detectors even when AI outputs were paraphrased or run through evasion tools.
- **Exact cues expert readers spotted:**
  1. **Lexical clichés** ("AI vocabulary" and canned framing).
  2. **Macro-level paragraph symmetry** (uniform paragraph lengths; rigid Hook -> 3-point body -> Summary template).
  3. **Unnaturally even formality and punctuation cadence** (zero organic shift in register, sentence texture, or risk-taking).

---

## 2. The Five Deep Linguistic Layers of AI Slop (Peer-Reviewed Evidence)

### Layer 1: Syntactic Templates Survive RLHF & Paraphrasing
- **Source:** Chantal Shaib et al., *"Detection and Measurement of Syntactic Templates in Generated Text"* (**EMNLP 2024**).
- **Finding:** LLMs recycle abstract **Part-of-Speech (POS) grammatical skeletons** at much higher rates than humans even when every content word changes. Roughly **76%** of model syntactic templates trace directly to pretraining data and persist through alignment/RLHF and paraphrasing.
- **How not to do it:** Audit consecutive sentences and paragraphs for **identical grammatical skeletons** (for example, repeating `[Subject] + [verb] + [object], [present participle]...` or repeating `Not X; Y` / `نیست؛ ...` across bullets). Vary clause entry points deliberately: open one sentence with a plain concrete actor, the next with a date/place or subordinate `when`/`because` clause, the next with a direct question or parenthetical qualification.

### Layer 2: The Biber Grammatical Imprint (Instruction-Tuning Makes It Worse)
- **Source:** Alex Reinhart, David West Brown, Ben Markey, Michael Laudenbach et al., *"Do LLMs write like humans? Variation in grammatical and rhetorical styles"* (**PNAS 2025**).
- **Finding:** Measuring 67 Douglas Biber corpus-linguistics features across parallel corpora (GPT-4o, Llama 3 base vs. instruct):
  - **Present participial clauses (`-ing` clauses):** LLMs use them at **2× to 5×** the human rate.
  - **Nominalizations (`-tion`, `-ment`, `-ity`, `-ness`):** LLMs use them at **1.5× to 2×** the human rate, creating an overly dense, noun-heavy, bureaucratic register even when asked to be casual.
  - **Agentless passives:** Models like GPT-4o use agentless passives at roughly **0.5×** the human rate. Blindly banning all passive voice actually makes prose *less* human when an ordinary passive keeps old-to-new topic focus smooth.
  - **Stance & interpersonal markers:** Instruction-tuned models suppress human epistemic hedges, pronouns, and personal viewpoint in favor of flat, pseudo-authoritative declarations. Remarkably, **base models mirror human register variation much closer than instruction-tuned models** — RLHF creates the hyper-polished monoculture.
- **How not to do it:** Cut excess `-ing` participial tack-ons and bloated nominalizations, keep genuine human stance/hedges (`perhaps`, `in practice`, `at least here`), and allow natural agentless passives whenever the receiver is the paragraph's topic.

### Layer 3: The Three-Pillar Slop Taxonomy & Why LLMs Cannot Judge Their Own Slop
- **Source:** Chantal Shaib, Tuhin Chakrabarty, Diego Garcia-Olano & Byron C. Wallace, *"Measuring AI 'Slop' in Text"* (**COLM 2026** / `arXiv:2509.19163`).
- **Taxonomy (from interviews with journalists, editors, linguists, and philosophers):**
  1. **Information Utility:** Propositional idea density and token entropy (slop pads low idea density with fluent filler) + tight **Relevance** (no wandering into generic platitudes).
  2. **Information Quality:** Factuality + calibrated **Subjectivity/Stance** (having a grounded perspective instead of hollow neutrality).
  3. **Style Quality:** Lexical and syntactic diversity, genuine coherence, and register fit (avoiding listicle-as-default).
- **Critical operational warning:** Professional copy editors flagged **~34%** of evaluated AI outputs as slop, while frontier LLM-as-a-judge models flagged only **3% to 8%**. Simple syntax-only feature models outperformed LLM judges at predicting human slop ratings. **Never trust a model's own subjective verdict that its rewrite "sounds natural."** Always pair deterministic syntactic/structural scanning (`scan_slop.py`) with cold read-aloud review.

### Layer 4: The LAMP 7-Flaw Taxonomy of Professional Editors
- **Sources:** Tuhin Chakrabarty, Philippe Laban & Chien-Sheng Wu, *"Can AI writing be salvaged? Mitigating Idiosyncrasies and Improving Human-AI Alignment in the Writing Process through Edits"* (**ACM CHI 2025** / `arXiv:2409.14509`, 1,057 manually polished paragraphs); *"AI-Slop to AI-Polish?"* (**COLM 2025**); *"Art or Artifice?"* (**CHI 2024**).
- **Universal across all model families** (GPT-4o, Claude 3.5 Sonnet, Llama 3.1 70B exhibited the same seven flaws):
  1. **Cliché** (tired metaphors and prefabricated idioms).
  2. **Unnecessary / Redundant Exposition** ("spoon-feeding" the reader by re-explaining the moral or significance of an example that already made the point — telling over showing).
  3. **Purple Prose** (melodramatic, artificially grand phrasing).
  4. **Poor / Monotonous Sentence Structure** (uniform pacing and mechanical transitions).
  5. **Lack of Specificity & Detail** (abstract summaries where a concrete date, material detail, or actor belongs).
  6. **Awkward Word Choice & Collocations** (unnatural word pairings).
  7. **Tense Inconsistency** (accidental tense drift inside a paragraph).

### Layer 5: Information-Density Over-Smoothing, Homogenization & Macro-Discourse
- **Sources:**
  - Dmitry Kobak et al., *"Delving into LLM-assisted writing in biomedical publications through excess vocabulary"* (**Science Advances 2025**, `arXiv:2406.07016` — excess style-word spikes across PubMed abstracts, ≥13.5% showing LLM polishing).
  - Zhivar Sourati, Morteza Dehghani et al. (**Nature Human Behaviour** / **Trends in Cognitive Sciences**, 2025–2026) — even "grammar-only" LLM polishing homogenizes individual writing styles and strips personal, regional, and cultural markers.
  - Psycholinguistics & RST Discourse studies (Uniform Information Density / Structured Context Hypothesis, Tsipidi et al.; ACL/EMNLP RST comparisons, 2025–2026) — human academic writers **modulate information density** (spiking surprisal with a dense novel claim or concrete image, then easing with plain scaffolding) and nest arguments hierarchically, whereas LLMs produce a hyper-smoothed, flat-entropy cadence with paratactic symmetry.

### Layer 6: Distribution-Level Drift & Common-Token Inflation (Deft Research, May 2026)
- **Source:** Rosmine, *"Fixing LLM Writing with Distribution Fine-Tuning"* (Deft Research, May 2026, `https://deftwriting.com/research/distribution-fine-tuning`).
- **Key findings:**
  1. **Common function-word inflation drives 87.2% of the token-distribution gap ($L_2^2$):** Even without RLHF, standard SFT models diverge sharply from human distributions not just on buzzwords (`delve`, `—`), but on ordinary glue words: sentence-initial `"The"` (+90% over human frequency), `"was"` (+49%), `"is"` (+44%), `"are"` (+31%), `"that"` (+25%), `"."` (+19%), `"the"` (+19%), and high-frequency 3-gram templates (`"be used to"` 11×, `"It is a"` 12×, `"can be used"` 7×, `"the number of"` 3.7×).
  2. **Sentence-opener repetition:** At normal sampling temperatures (`T=0.7–0.8`), **43.8%–53.3%** of SFT outputs contain 3+ consecutive sentences starting with the same word or grammatical subject (vs. **17.4%** in human text).
  3. **Frontier abstract-noun spikes (GPT-5 vs. human):** Beyond em-dashes (5.1×), frontier models spike on managerial/analytical abstractions (`corridors` 45×, `norms` 43×, `align` 36×, `metrics` 27×, `engagement` 26×, `targeted` 5.1×, `identity` 5.0×, `trust` 4.9×).
  4. **Where human prose beats LLMs most massively:** Fine-grained evaluations show the largest gaps are **Depth (+146%: 35.5 → 87.5)** and **Creativity (+164%: 32.5 → 86.0)** — concrete, surprising, non-generic specificity rather than smooth surface summaries.
  5. **AI–AI Judge Bias (Laurito PNAS 2025; Panickssery NeurIPS 2024; Deft Table 9):** Frontier LLM judges score LLM outputs at `1.84–1.96` out of `2.0` against humans (preferring machine text >92% of the time). Polishing prose to sound "impressive" to an LLM makes it *more* obviously synthetic to human readers.

### Layer 7: "Idea Slop" — Conceptual Monoculture Beneath Grammatical Slop (Deft Research, September 2026)
- **Source:** Rosmine, *"Quantifying and Fixing 'Idea Slop'"* (Deft Research, September 2026, `https://deftwriting.com/research/idea-slop`), building on NoveltyBench (Zhang et al. 2025), Wenger & Kenett (2025), and Doshi & Hauser (2024).
- **Key finding:** Beneath lexical and syntactic clichés lies **Idea Slop** — extreme convergence on the same default names, framing moves, boilerplate disclaimers, and predictable argumentative beats across generations (e.g., 97–100% same placeholder names/locations; 63–89% identical defensive caveats like "writers won't be replaced" or "human review required"), **even when the prompt forces 50 distinct themes** (secondary framing overlap stays 60–99%).
- **How Idea Slop ruins long-form essays:**
  - **Autopilot boilerplate caveats & symmetrical hedges:** Repeating the exact same defensive moves (*"None of the participants needed to conspire..."*, *"The issue was never whether X; they do. The issue was..."*, *"To question X is not to whitewash Y... Those realities are indisputable. The analytical question is..."*, *"Questioning X takes nothing away from Y..."*). State an analytical distinction once cleanly, or let evidence carry it without throat-clearing disclaimers.
  - **Pre-chewed topic sentences & premature payoffs:** Opening every paragraph with an abstract thesis label (*"Two public gestures... aptly captured... with unsettling economy"*) or dumping a sharp satirical turn into the opening paragraphs before the essay has earned the context for it to land.
  - **Monolithic "summary brick" paragraphs:** Cramming 3–4 separate narrative or analytical turns into a single 350–450 word block with no breathing room instead of changing paragraphs whenever the camera, time period, or logical turn shifts.
- **How to defeat Idea Slop:** Build from a genuine structural outline before drafting prose; give every paragraph **one clear job and earned placement** in the arc; cut repeated defensive caveats; let concrete scenes and contradictions do the work instead of smooth meta-commentary.

---

## 3. Persian (Farsi) Stylometry & LLM Detection Findings (2024–2026)

Peer-reviewed Persian NLP and stylometry studies (ParsBERT/DeBERTa + stylometric hybrids, PARSI authorship frameworks, function-word and POS-bigram classifiers) identify four Persian-specific machine tells:
1. **Excessive formal uniformity & register flattening:** Persian LLMs hold an unnaturally even textbook register across every paragraph, missing the organic shifts of educated Iranian prose (Dariush Ashouri / Mehdi Sahabi).
2. **Function-word & POS-bigram monotony:** Mechanical repetition of `از، در، به، که` chains, triple-ezafe stacks, and identical sentence-ending cadence (`... است. ... می‌شود. ... می‌سازد.`).
3. **Compound-verb & nominalization bloat:** Heavy reliance on passive/bureaucratic light-verb frames (`صورت گرفت`, `انجام شد`, `مورد ... قرار گرفت`, `نقش ... را ایفا می‌کند`, `از ... برخوردار است`) and abstract `ـسازی / ـگرایی / ـپذیری` clusters where a direct Persian finite verb exists.
4. **Semicolon-disguised & negative-imperative `Not X; Y` staging:** Even after removing `نه X، بلکه Y`, LLMs default to `... نمی‌کنیم؛ ...`, `... نیست؛ ...`, `... نبودند؛ ...`, `... ندارد؛ ...`, `... نکنید؛ ...`, and `... نروید؛ ...` in both prose and bullet lists.

---

## 4. Practical Checklist: How NOT to Write AI Slop (Without Destroying Voice)

1. **Break syntactic template chains (Shaib 2024):** Never let 3+ consecutive sentences or bullets share the same grammatical opening or `Not X; Y` polarity.
2. **Cut `-ing` participial bloat and zombie nominalizations (Reinhart 2025):** Check EN prose for stacked `, V-ing...` clauses (2–5× human rate) and `-tion/-ment/-ity` noun piles (1.5–2× human rate). Do **not** blindly ban natural agentless passives when topic flow needs one.
3. **Kill redundant exposition / spoon-feeding (Chakrabarty 2025):** Once a concrete example, quote, or garment detail proves the point, stop — cut trailing `"This means that..."`, `"In other words,..."`, `"این نشان می‌دهد که..."`, and closing morals.
4. **Vary information density & paragraph length (Russell 2025; UID/RST):** Mix a tight 2-sentence paragraph with a richer developed paragraph; place high-specificity evidence (dates, measurements, names, quotes) next to plain, unhurried connecting clauses instead of uniform medium-length summary blocks.
5. **Preserve real authorial stance & human voice (Sourati/Dehghani 2026):** Never let an "editing pass" sand off authorial accumulating clauses, earned hedges, dry humor, or domain-exact humanities terminology into generic blog prose.
6. **Hunt distributional glue & Idea Slop (Deft Research 2026):** Audit sentence-initial `"The ..."` chains (+90% LLM spike), copula/3-gram bloat (`"It is a"`, `"be used to"`), repeated defensive caveats (`"not a conspiracy"`, `"to question X is not to whitewash Y"`, `"the issue was never whether"`), and monolithic 350+ word brick paragraphs that mash multiple turns together. Break paragraphs whenever the scene, timeframe, or argument genuinely turns, and earn sharp satirical or structural payoffs at the right place in the arc rather than front-loading them.
7. **Never rely on LLM self-judgment (Shaib 2026; Laurito 2025; Deft 2026):** Frontier LLM judges favor machine prose >92% of the time. Always pair `python3 ../avoid-ai-writing/scripts/scan_slop.py <file> --lang auto --context academic` with a cold read-aloud check for flow, paragraph turns, and conceptual originality.
