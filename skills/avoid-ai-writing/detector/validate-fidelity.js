#!/usr/bin/env node
/**
 * Advisory wording review and partial mechanical fidelity checks.
 *
 * Recognized quotation, date, entity and predicate changes can block the gate.
 * Regex checks are incomplete; passing does not prove semantic fidelity.
 * The 68%/55% four-word overlap alarms are local editing heuristics only.
 * The legacy de-ai mode has no overlap target. Stylistic matches are advisory
 * in every mode. No result establishes authorship or predicts a detector label.
 *
 * Usage:
 *   node detector/validate-fidelity.js [--mode surgical|compress|de-ai] <original-file> <rewritten-file>
 */

const FidelityValidator = (() => {
  const DOUBLE_QUOTE_RE = /(?:"([^"\n]{10,400})"|“([^”\n]{10,400})”)/g;
  const YEAR_RE = /\b(?:1[89]\d{2}|20\d{2})\b/g;
  const DATE_PHRASE_RE = /\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:\d{1,2},\s+)?(?:1[89]\d{2}|20\d{2})\b/g;
  const HYPHENATED_QUANTITY_RE = /\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|eighteen|twenty|thirty|forty|fifty|hundred)(?:-[a-z]+){1,5}\b/gi;
  const PROPER_SEQUENCE_RE = /\b[A-ZÀ-ÖØ-Þ][\p{L}'’-]+(?:[ \t]+[A-ZÀ-ÖØ-Þ][\p{L}'’-]+)+\b/gu;

  const EVIDENTIARY_INVERSIONS = [
    {
      code: 'spatial-inversion-inside-outside',
      sourceRe: /\binside\b|\bat\s+Tehran['’]s\s+Shahid\s+Shiroudi\s+Stadium\s+during\b/i,
      badRewriteRe: /\boutside\s+Tehran['’]s\s+Shahid\s+Shiroudi\s+Stadium\b|\boutside\s+Shahid\s+Shiroudi\b/i,
      missingSourceCheck: false,
      message: 'Spatial predicate inverted ("inside/at" -> "outside"). Verify scene location against source.',
    },
    {
      code: 'acoustic-inversion-silence-singing',
      sourceRe: /\bin\s+silence\b/i,
      badRewriteRe: /\b(?:sang|singing)\s+the\s+national\s+anthem\b/i,
      missingSourceCheck: true,
      message: 'Factual behavior inverted ("in silence" -> "sang/singing the national anthem").',
    },
    {
      code: 'legal-inversion-seized-frozen',
      sourceRe: /\bassets?\s+seized\b|\bseized\b|\bconfiscat/i,
      badRewriteRe: /\bassets?\s+frozen\b/i,
      missingSourceCheck: true,
      message: 'Legal predicate altered ("seized" -> "frozen"). Asset seizure/confiscation and freezing are distinct legal acts.',
    },
    {
      code: 'garland-laurel-mutation',
      sourceRe: /\bgarland\s+of\s+flowers\s+around\s+his\s+neck\b/i,
      badRewriteRe: /\blaurel\s+wreath[^.]*atop\s+his\s+head\b/i,
      missingSourceCheck: true,
      message: 'Cultural/factual detail mutated ("garland of flowers around his neck" -> "laurel wreath atop his head").',
    },
  ];

  const HUMANIZER_SLOP_PATTERNS = [
    { re: /\bfull\s+disclosure\s*:/i, label: '"Full disclosure:" (performed candor / humanizer tic)' },
    { re: /\bremained\s+seated\s+in\s+their\s+seats\b/i, label: '"remained seated in their seats" (tautological humanizer redundancy)' },
    { re: /\binstitutions\s+with\s+which\s+he\s+rails\b/i, label: '"with which he rails" (broken preposition from synonym-swapping paraphraser)' },
    { re: /\bstand\s+on\s+their\s+own\s+credits\b/i, label: '"stand on their own credits" (mangled idiom from paraphraser)' },
    { re: /\bpop\s+[A-Z][\p{L}'’]+s\s+balloon\b/u, label: '"pop [Name]\'s balloon" (out-of-register humanizer slang)' },
    { re: /\blet['’]?s\s+be\s+honest\b/i, label: '"let\'s be honest" (performed candor)' },
    { re: /\bhere['’]?s\s+the\s+thing\s*:/i, label: '"here\'s the thing:" (throat-clearing opener)' },
  ];

  const RLHF_SYNTACTIC_TELLS = [
    {
      code: 'rlhf-staged-staccato-beat',
      re: /(?:^|[.!?]\s+)(?:His|Her|Their|Its|The)\s+(?:reaction|response|effect|result|contrast|posture|shift|message|answer|outcome)\s+was\s+(?:instead\s+)?[\p{L}-]+\./gu,
      message: 'Staged 4-5 word copula beat (e.g. "His reaction was kinetic."). Review whether this beat adds meaning in its surrounding paragraph.',
    },
    {
      code: 'rlhf-prechewed-economy-opener',
      re: /\bcapture\s+the\s+contemporary\s+predicament\s+of\b[^.]*\bwith\s+unsettling\s+economy\b/gi,
      message: 'Pre-chewed conceptual opener ("capture the contemporary predicament of... with unsettling economy").',
    },
    {
      code: 'rlhf-biography-comma-appositive',
      re: /,\s+the\s+(?:former|late|renowned|veteran|acclaimed)\s+[\p{L}\s-]{5,45}\s+and\s+(?:father|mother|brother|sister|son|daughter|author|director|founder)\s+of\s+the\s+/gu,
      message: 'Textbook LLM biographical comma-appositive (", the former [role] and [relation] of the..."). Break into an independent clause, parenthetical, or drop the double definite-article appositive.',
    },
    {
      code: 'rlhf-participial-ing-tail',
      re: /,\s+(?:refusing|underscoring|highlighting|demonstrating|signaling|cementing|turning|transforming)\s+to\s+[^.]{10,80}\./gu,
      message: 'Formulaic trailing participial clause (", refusing to..."). Rewrite as a finite verb clause or coordinate verb.',
    },
    {
      code: 'rlhf-top1-collocation-chain',
      re: /\b(?:stepped\s+to\s+the\s+microphone\s+to\s+announce|elbows\s+flared\s+outward|rose\s+to\s+their\s+feet\s+in\s+silence\s+while\s+others\s+stayed\s+seated|reliably\s+handed\s+down\s+upon\s+him|in\s+a\s+perverse\s+institutional\s+sense|possessed\s+an\s+ounce\s+of\s+political\s+intelligence|fastest\s+way\s+to\s+deflate)\b/gi,
      message: 'Retained top-1 RLHF collocation from AI draft. Replace with the author\'s authentic phrasing or lower-predictability human syntax.',
    },
    {
      code: 'rlhf-meta-transition-template',
      re: /(?:^|[.!?]\s+)(?:The\s+issue\s+was\s+never\s+whether|What\s+makes\s+[^.]{3,50}\s+so\s+revealing\s+is|The\s+question\s+is\s+what\s+happens\s+when|It\s+was\s+not\s+only\s+that)\b/g,
      message: 'Repeated meta-argumentative sentence template.',
    },
    {
      code: 'rlhf-dramatic-colon-reveal',
      re: /\b(?:The\s+(?:best|worst|hardest|strangest|real|key|crucial)\s+part|The\s+detail\s+that\s+makes\s+it\s+work|The\s+uncomfortable\s+truth)\s*:\s+[a-z]/g,
      message: 'Dramatic colon reveal ("The best part: ..."). State the point in a plain sentence.',
    },
    {
      code: 'rlhf-imperative-conditional-question',
      re: /(?:^|[.!?]\s+)(?:Still,\s+|But\s+|Yet\s+)?(?:[Tt]ake\s+away|[Rr]emove|[Ss]trip\s+away)\s+the\s+[^?]{15,120},\s+and\s+what\s+(?:exactly\s+)?(?:is\s+left|remains)\s+of\b/g,
      message: 'RLHF imperative-conditional rhetorical question ("Take away X, Y, and Z, and what is left of..."). Review whether the rhetorical question carries a real argument; preserve it when it does.',
    },
    {
      code: 'rlhf-standalone-imperative-triad',
      re: /(?:^|[.!?]\s+)(?:Give|Send|Offer|Pardon|Invite|Put|Hand|Grant)\s+[^.]{15,90},\s+(?:send|give|offer|put|drape|place|finance|bankroll|broadcast|invite)\s+[^.]{15,120},\s+and\s+(?:offer|finance|bankroll|send|give|put|let|watch)\s+[^.]{10,90}\./g,
      message: 'Standalone 3-part imperative triad ("Give X, send Y, and offer Z."). Review whether the list is padded or serves the counterfactual.',
    },
    {
      code: 'rlhf-participial-closer-opener',
      re: /(?:^|[.!?]\s+)(?:Stripped|Deprived|Shorn|Robbed|Divested)\s+of\s+the\s+[^,]{10,80},\s+(?:his|her|their|its|the)\s+[^.]{10,80}\./g,
      message: 'Sentence-initial past-participial closer ("Stripped of the..., his late films would..."). Review whether the closer repeats a point already made.',
    },
    {
      code: 'rlhf-wire-service-court-lead',
      re: /(?:^|[.!?]\s+)(?:Only|Just)\s+a\s+week\s+(?:earlier|before[^,]{0,25}),\s+Branch\s+26\s+of\s+(?:the\s+)?Tehran(?:['’]s)?\s+Revolutionary\s+Court\s+had\s+(?:handed|given)\s+him\s+(?:a\s+new|another)\s+five-year-and-one-month\s+prison\s+(?:sentence|term)\s+in\s+absentia\s+and\s+ordered\s+his\s+(?:assets|property)\s+seized\./g,
      message: 'Sentence resembles a previously reviewed wire-service construction. Check context and provenance; do not force inversion or introduce a causal relation.',
    },
  ];

  function normalizeWhitespace(s) {
    return s.replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/\s+/g, ' ').trim();
  }

  function tokenizeWords(text) {
    return (
      normalizeWhitespace(text.replace(/https?:\/\/[^\s)]+/g, " "))
        .toLowerCase()
        .match(/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/gu) || []
    );
  }

  function extractNgrams(tokens, n) {
    const set = new Set();
    for (let i = 0; i <= tokens.length - n; i++) {
      set.add(tokens.slice(i, i + n).join(' '));
    }
    return set;
  }

  function extractInlineQuotes(text) {
    const out = [];
    let m;
    const rx = new RegExp(DOUBLE_QUOTE_RE.source, 'g');
    while ((m = rx.exec(text)) !== null) {
      const inner = normalizeWhitespace(m[1] || m[2] || '');
      if (inner.split(/\s+/).length >= 3) {
        out.push(inner);
      }
    }
    return out;
  }

  function extractUniqueMatches(re, text) {
    const m = text.match(re) || [];
    return [...new Set(m.map((x) => normalizeWhitespace(x)))];
  }

  function validateFidelity(original, rewritten, options = {}) {
    const mode = options.mode || 'surgical';
    const errors = [];
    const warnings = [];
    const err = (code, message) => errors.push({ code, message });
    const warn = (code, message) => warnings.push({ code, message });

    const normOrig = normalizeWhitespace(original);
    const normNew = normalizeWhitespace(rewritten);
    const normNewLower = normNew.toLowerCase();

    // 1. Inline Double-Quoted Strings Lock
    const origQuotes = extractInlineQuotes(original);
    for (const q of origQuotes) {
      if (!normNew.includes(q)) {
        err('inline-quote-mutated', `Inline quotation modified or removed: "${q}"`);
      }
    }

    // 2. Years & Dates Lock
    const origYears = extractUniqueMatches(YEAR_RE, original);
    for (const y of origYears) {
      if (!normNew.includes(y)) {
        err('year-missing', `Year present in original is missing in rewrite: ${y}`);
      }
    }
    const origDates = extractUniqueMatches(DATE_PHRASE_RE, original);
    for (const d of origDates) {
      if (!normNew.includes(d)) {
        if (mode === 'de-ai') {
          warn('date-reformatted', `Date phrase reformatted (verify exact date is preserved): "${d}"`);
        } else {
          err('date-missing', `Date phrase present in original is missing or altered in rewrite: "${d}"`);
        }
      }
    }

    // 3. Hyphenated Quantities Lock
    const origQuantities = extractUniqueMatches(HYPHENATED_QUANTITY_RE, original);
    for (const q of origQuantities) {
      if (!normNewLower.includes(q.toLowerCase())) {
        warn('quantity-altered', `Compound number/duration altered or dropped: "${q}"`);
      }
    }

    // 4. Proper Noun Sequences Lock
    const STOP_PROPER = new Set([
      'The First', 'The Second', 'In May', 'On November', 'When The', 'To Be', 'Then Again', 'In A', 'Without The', 'Two Postures', 'Political Economy',
    ]);
    const origPropers = extractUniqueMatches(PROPER_SEQUENCE_RE, original).filter(
      (p) => !STOP_PROPER.has(p) && p.length >= 6
    );
    const missingPropers = origPropers.filter((p) => !normNew.includes(p));
    if (missingPropers.length > 0) {
      if (mode === 'surgical') {
        err('proper-noun-mutated', `Named entity / proper-noun phrase missing or mutated: ${missingPropers.join(', ')}`);
      } else {
        warn('proper-noun-rephrased', `Named entity phrase rephrased (verify entity is still named accurately): ${missingPropers.join(', ')}`);
      }
    }

    // 5. Evidentiary Predicate & Antonym Guard (Always Hard Error in All Modes)
    for (const check of EVIDENTIARY_INVERSIONS) {
      if (check.sourceRe.test(original) && check.badRewriteRe.test(rewritten)) {
        if (!check.missingSourceCheck || !check.sourceRe.test(rewritten)) {
          err(check.code, check.message);
        }
      }
    }

    // 6. Humanizer Slop & Fake-Candor Ban (Always Hard Error in All Modes)
    for (const pat of HUMANIZER_SLOP_PATTERNS) {
      if (!pat.re.test(original) && pat.re.test(rewritten)) {
        err('humanizer-slop-injected', `Rewrite injected banned humanizer/paraphraser tic: ${pat.label}`);
      }
    }

    // 7. Advisory wording retention; these measurements cannot identify authorship.
    const origTokens = tokenizeWords(original);
    const newTokens = tokenizeWords(rewritten);
    const orig4 = extractNgrams(origTokens, 4);
    const new4 = extractNgrams(newTokens, 4);

    let shared4 = 0;
    for (const g of new4) {
      if (orig4.has(g)) shared4++;
    }
    const rewriteSpinePrecision = new4.size > 0 ? shared4 / new4.size : 1;
    const origSpineRecall = orig4.size > 0 ? shared4 / orig4.size : 1;

    if (mode !== 'de-ai') {
      const minPrecision = mode === 'surgical' ? 0.68 : 0.55;
      if (origTokens.length >= 60 && rewriteSpinePrecision < minPrecision) {
        warn(
          'human-spine-review',
          `Only ${(rewriteSpinePrecision * 100).toFixed(1)}% of four-word spans in the rewrite match the input (local review threshold ${Math.round(minPrecision * 100)}% for --mode ${mode}). Review whether the authorized edit preserves voice and meaning. This heuristic is not an authorship test or a reason to force more overlap.`
        );
      }
    }

    // 8. Stylistic candidates are advisory in every mode.
    for (const tell of RLHF_SYNTACTIC_TELLS) {
      const matches = rewritten.match(tell.re);
      if (matches && matches.length > 0) {
        warn(tell.code, `${tell.message} Matched: ${matches.slice(0, 3).map((m) => `"${m.trim()}"`).join('; ')}`);
      }
    }

    return {
      ok: errors.length === 0,
      mode,
      errors,
      warnings,
      stats: {
        wordsBefore: origTokens.length,
        wordsAfter: newTokens.length,
        quotesChecked: origQuotes.length,
        properNounsChecked: origPropers.length,
        fourGramOverlapPct: Number((rewriteSpinePrecision * 100).toFixed(1)),
        origSpineRecallPct: Number((origSpineRecall * 100).toFixed(1)),
      },
    };
  }

  function formatReport(res) {
    const lines = [];
    lines.push(
      res.ok
        ? `PASS (recognized mechanical checks only) [validate-fidelity --mode ${res.mode}] — 4-gram overlap with input: ${res.stats.fourGramOverlapPct}% | Input recall: ${res.stats.origSpineRecallPct}% | Words: ${res.stats.wordsBefore} -> ${res.stats.wordsAfter}`
        : `FAIL [validate-fidelity --mode ${res.mode}] — ${res.errors.length} error(s) | 4-gram overlap with input: ${res.stats.fourGramOverlapPct}%`
    );
    for (const e of res.errors) lines.push(`  error   [${e.code}] ${e.message}`);
    for (const w of res.warnings) lines.push(`  warning [${w.code}] ${w.message}`);
    return lines.join('\n');
  }

  return { validateFidelity, formatReport };
})();

if (typeof module !== 'undefined' && module.exports) {
  module.exports = FidelityValidator;
}

if (typeof require !== 'undefined' && typeof module !== 'undefined' && require.main === module) {
  const fs = require('node:fs');
  const rawArgs = process.argv.slice(2);
  let mode = 'surgical';
  const positional = [];
  for (let i = 0; i < rawArgs.length; i++) {
    const a = rawArgs[i];
    if (a === '--mode') {
      mode = rawArgs[++i] || 'surgical';
    } else if (a.startsWith('--mode=')) {
      mode = a.slice('--mode='.length) || 'surgical';
    } else {
      positional.push(a);
    }
  }
  const [origPath, newPath] = positional;
  if (!origPath || !newPath || !['surgical', 'compress', 'de-ai'].includes(mode)) {
    console.error('usage: node detector/validate-fidelity.js [--mode surgical|compress|de-ai] <original-file> <rewritten-file>');
    process.exit(2);
  }
  const res = FidelityValidator.validateFidelity(
    fs.readFileSync(origPath, 'utf8'),
    fs.readFileSync(newPath, 'utf8'),
    { mode }
  );
  console.log(FidelityValidator.formatReport(res));
  process.exit(res.ok ? 0 : 1);
}
