# Phase 4: Multi-Role Adversarial Review, Selective Freeze & Editorial Report

Load this sheet **only after Phase 3 (`run_all_gates.py --draft-only`) passes with 0 hard violations**. Never skip this phase, and never trust regexes or PDF-to-PDF diffs alone.

---

## 1. Why Separate Roles Are Mandatory (Peer-Reviewed Calibration)

- **Tan et al. (ACL 2026)**: Single-agent or target-only refinement boosts surface fluency while silently dropping parenthetical clauses and adding `+65%` hallucinated elaborations. Every fluency pass MUST be paired with bilingual parity checks.
- **Ferstler et al. (EMNLP 2026)**: LLM-as-a-Judge "fluency scores" systematically reward homogenized translationese over authentic literary texture. Never certify a book with an ungrounded fluency score.
- **Zhang & Bhattacharjee (EMNLP 2026)**: Explicitly audit against the Three Author-Stigmatising Hazards—**Voice Collapse**, **Connotation Flattening**, and **Hedging Erasure**—plus **Prompt Residue** (`[Silence Retained]`, `{{FN_FA:...}}`, `[BLOCK_ID]`).
- **Rezaeimanesh et al. (NAACL 2025, `PersianIdioms`)**: Audit **Contextual Idiom Accuracy & Register** separately from surface fluency, with full surrounding paragraph context visible.
- **MAATS / CHORUS Multi-Agent MQM Architecture (2025–2026)**: Decompose review into distinct MQM-aligned roles on clean context slices so no single agent suffers anchoring bias.

---

## 2. Environment Routing (Local IDE vs. Sandboxed Subagents)

- **Local Agent Harnesses**: Spawn parallel read-only subagents against bounded local chapter/source paths (`4`–`6` slices covering **100%** of blocks).
- **Sandboxed Subagents (No Local Filesystem Access)**: Read slice files in the **main agent**, pass self-contained inline text payloads in the subagent prompt, receive structured Markdown/JSON diffs back, and apply **all** edits deterministically in the main agent. Never allow translation subagents to run master build scripts.

---

## 3. Three Independent Skeptical Audit Roles (100% Slice Coverage)

Split the manuscript into `4`–`6` chapter slices covering 100% of blocks and run three distinct lenses:

### Role 1: Bilingual Fidelity Auditor (EN vs. FA Side-by-Side)
Check **only** adequacy, completeness, and semantic exactitude:
- Dropped clauses, dropped verbs, dropped paired-dash or parenthetical sub-clauses, and short-block compression (`>= 45` chars).
- Mistranslated idioms, false friends (see Phase 2 Trap Table), domain nouns (`commodities` vs. `کالاهایِ اساسی`, anatomical/legal/geographical exactness: *ancient theatre* vs. *amphitheatre*, *region* vs. *state*, unspecified *cousin*).
- Unprinted historical/biographical interpolations, invented qualifiers, euphemisms, calendar/unit/rate slips (`$X a day` vs. `a night`, `miles` → `مایل`).
- Clause-aligned `—`, `[...]`, `(...)`, `!` parity and authentic source metaphors preserved.

### Role 2: Blind Monolingual Persian Native-Voice Critic (FA *Without* EN)
Read stitched Persian chapters **cold, without English beside them**, as an educated Iranian literary reader (Ashouri / Sahabi ear):
- **English syntax skeletons that slipped past regexes**: post-verbal tails, clunky `، که ... که` chains, unnatural topic-focus flow, awkward participial wedges, redundant `او`/`آنان` pronoun chains, backshifted indirect speech, inanimate plural verb slips.
- **Borrowed English metaphorical skeletons**: `الکتریکی‌تر` → `پرشراره‌تر`, `قدرتِ مغناطیسی` → `کششِ مسحورکننده`, `در پوستِ خودم جا بگیرم` → `در کالبدِ خویش آرام بگیرم`.
- **Musicality, rhythm & verse**: sing-song cadence, snowballing anaphora, deadpan comedic timing, close-proximity same-root echoes (`شکیل / شیکی`), metered verse with true *qafiyeh* rhyme and zero filler words.
- **Subtle register & AI-slop drift**: ceremonial inflation on plain English, newsroom/NGO buzzwords, `نیست؛ ...` negative-parallelism pivots, spoon-feeding closing morals, typos (`پیدایش بود`, `دارم می‌خواهم`).

### Role 3: Apparatus, Chronology & Cross-File Sync Auditor
- Verify every proper noun, character name, book title (`<u>*...*</u>`), middle initial, and key term matches **verbatim** across chapters, `Master Glossary.md`, `Translator Critical Endnotes.md`, Notes, Bibliography, Illustration Credits, and Index.
- Verify **micro-chronology**: never transfer Event A's age/date onto Event B in a chapter guide or endnote; verify all Shamsi conversions algorithmically (`g2j`/`j2g`); verify every "correction" of the source author against primary/encyclopedic sources.
- Purge invented psychological motives and tag external historical background (`خارج از متنِ [نویسنده]`) separately from the source text.
- Verify zero leaked pipeline markup (`{{FN_FA:...}}`, `#en[...]`, `[01_CH01...]`) or raw Markdown pipe tables (`|`) in apparatus files.

---

## 4. Adjudication, Zero-Spot-Fix Sweep & Selective Freeze

1. **Lead-Editor Adjudication**: Whenever Role 2 (Fluency) conflicts with Role 1 (Tier-1 Source Fidelity), **Tier-1 Source Fidelity wins** unless explicitly adjudicated by the publisher/editor. Log demonstrable errors vs. stylistic trade-offs in `Error Register.csv`.
2. **Zero-Spot-Fix Book-Wide Sweep**: Any rule refined on one block (a renamed character, rank, contextual transliteration, gesture, or syntax habit) MUST be swept across **100% of chapters and apparatus** in the same turn and added as a regression rule in `book_profile.json` / `audit_chapters.py`.
3. **Selective Freeze Protocol (SHA-256 Enforced — Anti-Churn)**: Once a chapter/passage passes close reading for both fidelity and voice, **lock it deterministically** with `chapter_orchestrator.py freeze --project-root <dir> --chapter <CH> --note "Passed blind critic"` (which stores per-block SHA-256 hashes in `Editorial Archive/Production/freeze_manifest.json` and writes a snapshot in `Editorial Archive/Snapshots/`). `run_all_gates.py` automatically runs `verify-freeze` and **blocks** any accidental modification to a frozen block. To make a deliberate surgical fix later, explicitly unlock only the affected block(s) via `chapter_orchestrator.py unfreeze --project-root <dir> --chapter <CH> --blocks <ID> --reason "<why>"` before editing. Never run blanket whole-book AI rewrites over mature drafts.
   - *(Optional flywheel)*: Mine standout approved blocks into a local style bank with `retrieve_exemplars.py ingest-approved --en <EN> --fa <FA> --out "<dir>/Editorial Archive/Production/exemplars_local.jsonl"` so future chapters and books inherit your approved house voice automatically.
4. **Re-Run Hard Gates**: Re-run `python3 skills/bmp-persian/scripts/run_all_gates.py --project-root <dir> --draft-only -v` and verify `100%` block ID parity against the pre-pass snapshot.

---

## 5. Candid Editorial Report ("Nagging Doubts & Judgment Calls")

Save `<Book> — Report.md` (and summarize concisely at handoff) covering:
- **(a) Readiness verdict** (ready, ready pending external print/AT checks, or needs work)
- **(b) What was done & exact gate pass counts**
- **(c) What was found and fixed**
- **(d) Top 5–8 toughest judgment calls ("What is nagging me")** with exact `[BLOCK_ID]`, English original, chosen Persian rendering, and viable alternative
- **(e) Anything unverified or deserving human eye**

Never overclaim "100% perfection."
