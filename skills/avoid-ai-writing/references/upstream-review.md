# Writing-Skill Source Review

The screenshot names conorbronsdon/avoid-ai-writing and ASD-STE100. It identifies
no ASD repository author. The ASD implementation below is a selected reference,
not a uniquely identified repository inferred from the screenshot.

## Reviewed sources and scope

Reviewed [avoid-ai-writing at cc1d34319b4cc599bf503b80d35d7442bcde8047](https://github.com/conorbronsdon/avoid-ai-writing/tree/cc1d34319b4cc599bf503b80d35d7442bcde8047)
(MIT; Conor Bronsdon). This is already the basis of our local adaptation. Preserve
its original baseline in UPSTREAM.json; a later review does not mean every upstream
file was upgraded. The existing local academic/humanities exemptions and advisory
fidelity heuristics remain. No upstream executable was installed during this review.

Useful newer guidance makes reports answer to the final output: return one finished
version, keep an unchanged clean input unchanged, count actual editing passes, check
transformations across the whole editable span, and distinguish completed edits
from plans or reversions. Existing marks and house-style tools have limited mechanical
coverage; a pass cannot establish full semantic fidelity or style-guide compliance.

The upstream catalog now qualifies several older claims with exploratory corpus
evidence. Our revision removes unsupported universal claims about human/model rhythm,
vocabulary diversity and specific rhetorical shapes. It imports no corpus rates or
new classifier thresholds. No independent corpus experiment was run. Preserve
functional anaphora, recurring terms, real concessions and genuine three-part lists.

Reviewed [danyuchn/asd-ste100-skill at 9c351694439ea1171f36c65b91ba661e7a0499c8](https://github.com/danyuchn/asd-ste100-skill/tree/9c351694439ea1171f36c65b91ba661e7a0499c8)
(MIT; Dustin Yuchen Teng). Its useful contribution is instruction-level disambiguation: 
actors, conditions, consistent terms, preserved modality and temporal meaning, and
explicit limits on dictionary/compliance claims. See
[Technical Clarity](technical-clarity.md) for the actual local workflow.

The [upstream review](upstream-review.md) — updated 2026-11-24 — also incorporates a synthesis of five 2025–2026 authorities in [wikipedia-and-2026-structural-slop.md](wikipedia-and-2026-structural-slop.md) and the zero-dependency bilingual Python scanner [scripts/scan_slop.py](../scripts/scan_slop.py):
- **Wikipedia:Signs of AI writing** (2026 revision, WikiProject AI Cleanup) and its cited empirical literature: Sun et al. ICML 2025 (`arXiv:2502.12150`), Reinhart et al. PNAS 2025 (`pnas.2422455122`), El Attar et al. 2026 (`arXiv:2606.04177`), Sam Kriss (*NYT Magazine*, Dec 2025), Graphite *Five Percent* (2026), *The Economist* (July 2026), and `tropes.fyi`.
- **`blader/humanizer` v4.0.0** (`a32f24407364`, 2026-11-19): 26 strongest-first structural tells, explicit cross-language rule for negative parallelisms, bold-colon list fatigue, and restated headings.
- **`hardikpandya/stop-slop`** (`8da1f030185b`, 2026-03-17): False agency, narrator-from-a-distance, cut quotables, and the 5-dimension 50-point scoring rubric.
- **`0xNyk/unmachined` v0.5.1** (`36fb7c210136`, 2026-08-25): Deterministic Python pre-ship scoring, cross-output monoculture detection across multi-section books/courses, and the "never swap one monoculture for another" anti-staccato guard.
- **`conorbronsdon/avoid-ai-writing`** (`cd5573a185f3`, 2026-11-23): Latest wording calibrations retained alongside Human-Spine & Academic/Humanities preservation rules.

## Defaults deliberately rejected

Do not apply fixed sentence/paragraph lengths, universal active voice or simple
tenses, semicolon bans, a vocabulary whitelist or automatic hedge deletion to
scholarly or literary prose. Do not equate short plain writing with human authorship,
force staccato variation, prescribe synonym variety, or use a type-token threshold
as a classification test. English-only diagnostics do not validate Persian prose.

Do not copy the upstream default response headings over the user's requested output
format. Tool and validator upgrades require separate dependency review and tests;
reviewing a newer repository does not authorize replacing our customized runtime.
No claim is made that either skill can authenticate authorship or certify an aircraft
maintenance document.
