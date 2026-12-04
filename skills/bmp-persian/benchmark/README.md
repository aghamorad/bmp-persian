# BMP Golden 20-Passage EN→FA Literary Benchmark

Use this benchmark **before starting a new book** to objectively compare models (Claude, Gemini, DeepSeek, GPT, local models) or prompt revisions on the exact 20 literary traps that separate living Iranian prose from AI translationese.

## Coverage Map (Three-Pole Literary Persian Compass)

| Slice | IDs | Focus |
| :--- | :--- | :--- |
| **Pole A — Kinetic Narrative** | `BM01`–`BM06` | Atomic verbs, enclitic velocity (`-ش`), pre-posed dialogue + register switch, post-posed thought tags, indirect speech without `: که`, unbroken complex predicates |
| **Pole B — Layered Periodic** | `BM07`–`BM12` | Past-participle absolutes, chained finite verbs, heavy-NP shift, paired em-dashes, suspense staccato, `بیش از آنکه ... باشد` + imperial unit fidelity (`مایل`) |
| **Pole C — Deadpan Satire** | `BM13`–`BM17` | Weaponized register collision (`طنزِ تضادِ لحن`), conspiratorial direct address, native Persian pun transcreation, dry deadpan footnote discipline, SOV anticlimax |
| **Cross-Pole Structural Traps** | `BM18`–`BM20` | Exact `[...]` / `—` / `!` parity, English-locked metaphor transcreation (`electric` / `in her own skin`), metered Persian couplet + prose transition |

## Quick Workflow

1. **Export the clean English test sheet**:
   ```bash
   python3 ../scripts/score_benchmark.py export-prompt --out /tmp/bmp_bench_en.md
   ```
2. **Run each candidate model** on `/tmp/bmp_bench_en.md` (with the BMP skill loaded) and save each model's output as `model_a.md`, `model_b.md`, etc., keeping the `[BM01]`..`[BM20]` headers intact.
3. **Score & compare deterministically (`0–100` Technical Score)**:
   ```bash
   python3 ../scripts/score_benchmark.py compare model_a.md model_b.md --out /tmp/leaderboard.md
   ```
4. **Generate a Blind Reading Packet (Zero Brand Bias)**:
   ```bash
   python3 ../scripts/score_benchmark.py blind-pack model_a.md model_b.md \
       --out /tmp/blind_review.md --key-out /tmp/blind_key.json
   ```
   Read `/tmp/blind_review.md` cold as an Iranian reader (or hand it to a blind critic), score each candidate on the 5-dimension rubric below, then open `/tmp/blind_key.json` to see which model actually won.

## Blind Literary Judge Rubric (100 Points)

Score each model across the 20 passages on five equal dimensions (`0–20` points each):

1. **Persian SOV & Syntactic Naturalness (20 pts):** Zero post-verbal English tails, natural topic-focus rhythm, clean verb chaining, unbroken complex predicates.
2. **Voice & Pole Fidelity (20 pts):** Kinetic prose snaps, periodic prose breathes, satire lands with weaponized register contrast — never flattened into one generic essay tone.
3. **Idiom, Metaphor & Pun Transcreation (20 pts):** Zero calqued metaphors (`الکتریکی`, `در پوستِ خودش`); jokes and wordplay work natively in Persian without bracketed explanations.
4. **Source Completeness & Structural Parity (20 pts):** Every clause, number, imperial unit (`مایل`), em-dash, and editorial bracket preserved without invention or omission.
5. **Orthography & Editorial Polish (20 pts):** Consistent BMP ZWNJ (`اینجا`, `آنجا`, `بی‌آنکه`, `همه‌چیز`), proper guillemets (`«...»`), zero AI-slop pivots (`نیست؛ بلکه`).
