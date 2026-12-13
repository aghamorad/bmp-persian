#!/usr/bin/env python3
"""Zero-dependency bilingual (EN + FA) deterministic AI-slop scanner.

Combines structural and lexical signals from:
- Wikipedia:Signs of AI writing (2026 revision + 2023-2026 model eras)
- blader/humanizer v4.0.0 (ranked structural tells)
- hardikpandya/stop-slop (false agency, throat-clearing, quotables)
- 0xNyk/unmachined v0.5.1 (deterministic scoring + cross-item monoculture)
- tropes.fyi + Morad's Persian structural anti-slop catalog

Works in every harness without requiring Node.js.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# English patterns
# ---------------------------------------------------------------------------

EN_CRITICAL_PHRASES = [
    r"\bdelv(?:e|es|ed|ing)\b",
    r"\btapestry\b",
    r"\bstands as a testament\b",
    r"\btestament to\b",
    r"\bgame[- ]chang(?:er|ing)\b",
    r"\bdemystif(?:y|ies|ied|ying)\b",
    r"\bat its core\b",
    r"\btreasure trove\b",
    r"\bever[- ]evolving\b",
    r"\bevolving landscape\b",
    r"\bwatershed moment\b",
    r"\bindelible mark\b",
    r"\bembark(?:s|ed|ing)? on\b",
    r"\bin today'?s (?:fast[- ]paced|digital|modern|rapidly)\b",
    r"\bthe real (?:unlock|question|move|story) is\b",
    r"\bwhat really matters\b",
    r"\blet'?s (?:dive in|dive into|unpack|break this down|break it down|explore|take a closer look)\b",
    r"\bhere'?s (?:what you need to know|the thing|the kicker|why that matters)\b",
    r"\bmake no mistake\b",
    r"\blet that sink in\b",
    r"\bread that again\b",
    r"\bfull stop\.\b",
    r"\bmyriad\b",
    r"\bmultifaceted\b",
    r"\bunwavering\b",
    r"\bin the realm of\b",
    r"\bsupercharg(?:e|ed|ing)\b",
    r"\bunlock(?:s|ed|ing)? the power of\b",
    r"\bfashion'?s magic\b",
]

EN_AI_VOCAB_2023_2026 = [
    r"\bquietly\b",
    r"\bpivotal\b",
    r"\bcrucial\b",
    r"\bvibrant\b",
    r"\brobust\b",
    r"\bshowcas(?:e|es|ed|ing)\b",
    r"\bunderscor(?:e|es|ed|ing)\b",
    r"\bhighlight(?:s|ed|ing)\b",
    r"\bfoster(?:s|ed|ing)\b",
    r"\bbolster(?:s|ed|ing)\b",
    r"\bgarner(?:s|ed|ing)\b",
    r"\bleverag(?:e|es|ed|ing)\b",
    r"\bnavigat(?:e|es|ed|ing)\b",
    r"\bunpack(?:s|ed|ing)\b",
    r"\bseamless(?:ly)?\b",
    r"\bgroundbreaking\b",
    r"\bbreathtaking\b",
    r"\bstunning\b",
    r"\bcompelling\b",
    r"\blively\b",
    r"\bmeticulous(?:ly)?\b",
    r"\bintricat(?:e|ely|acies)\b",
    r"\binterplay\b",
    r"\bprofound(?:ly)?\b",
    r"\benduring\b",
    r"\bactually\b",
    r"\bdive deeper\b",
    r"\bserves? as\b",
    r"\bstands? as\b",
    r"\bfunctions? as\b",
    r"\boperates? as\b",
    r"\bboasts?\b",
]

# Exempt words in academic/humanities mode (keep genuine scholarly terms when isolated)
ACADEMIC_EXEMPT = {"interplay", "intricate", "intricacies", "meticulous", "meticulously", "enduring", "profound"}

EN_NEG_PARALLEL = [
    r"\bnot just\b[^.;\n]{2,80}\b(?:but|it'?s|they'?re|she|he|we|you)\b",
    r"\bnot only\b[^.;\n]{2,80}\bbut\b",
    r"\bnot merely\b[^.;\n]{2,80}\b(?:but|it'?s)\b",
    r"\bit'?s not\b[^.;\n]{2,55}[,;:\u2014]\s*it'?s\b",
    r"\bthis isn'?t\b[^.;\n]{2,55}[,;:\u2014]\s*it'?s\b",
    r"\bisn'?t about\b[^.;\n]{2,55}[,;:\u2014]\s*it'?s about\b",
    r"\brather than\b",
    r"\binstead of\b[^.;\n]{2,60},",
    r"\bnever [^.;\n]{3,45};\s*",
    r"\b(?:do|does|did|is|are|was|were|can|cannot|will|would)\s+not\b[^.;\n]{2,70};\s*",
    r"\b(?:don'?t|doesn'?t|didn'?t|isn'?t|aren'?t|wasn'?t|weren'?t|can'?t|won'?t)\b[^.;\n]{2,70};\s*",
    r"\bno\s+[a-z]+(?:\s+or\s+[a-z]+)?\b[^.;\n]{0,45};\s*",
    r"\bnot [^.,;\n]{2,40},\s*but (?:a |an |the |how |what |why |by |to |in )",
    r"\b(?:does|do|did) not just\b",
    r"\b(?:is|are|was|were) not [a-z][^.\n]{2,50}\.\s+(?:It|They|He|She|We) (?:is|are|was|were)\b",
]

EN_ING_TAILS = [
    r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|contributing to|cultivating|fostering|encompassing|showcasing|revealing|reminding us|making it)\b",
]

EN_FALSE_RANGE = [
    r"\b[Ff]rom [a-zA-Z0-9' -]{3,45} to [a-zA-Z0-9' -]{3,45}\b",
]

EN_CONCLUSIONS = [
    r"(?:^|\n|\.\s+)(?:In conclusion|Overall|Ultimately|In summary|In essence|At the end of the day|The bottom line is),",
]

# Chakrabarty et al. (ACM CHI 2025 LAMP #2): redundant exposition / spoon-feeding closers
EN_SPOONFEEDING = [
    r"\b(?:This means that|What this shows is|This demonstrates (?:how|that)|This illustrates (?:how|that)|In other words,)\b",
]

# Reinhart et al. (PNAS 2025): present participial clauses (2-5x human rate) & nominalizations (1.5-2x)
EN_PARTICIPIAL = re.compile(r",\s+[a-z]{3,}ing\b")
EN_NOMINALIZATION = re.compile(r"\b[a-z]{5,}(?:tion|tions|ment|ments|ity|ities|ness|ance|ence)\b", re.I)

FA_SPOONFEEDING = [
    r"این نشان می‌دهد که",
    r"به عبارتِ?\s+دیگر",
    r"به این معنا(?:ست)?\s+که",
    r"این ثابت می‌کند که",
]

EN_TRIAD = re.compile(
    r"\b[a-z][a-z\-]{2,18},\s+[a-z][a-z\-]{2,18},\s+and\s+[a-z][a-z\-]{2,18}\b"
)

# ---------------------------------------------------------------------------
# Persian (Farsi) patterns
# ---------------------------------------------------------------------------

FA_NEG_PARALLEL = [
    r"نه\s+[^،؛.\n]{3,65}\s+(?:بلکه|و نه)\b",
    r"(?:فقط|صرفاً|تنها)\s+[^،؛.\n]{3,55}\s+نیست",
    r"(?<![\u0600-\u06ff\u200c])نیست(?:ند)?؛\s*",
    r"(?<![\u0600-\u06ff\u200c])نبود(?:ند)?؛\s*",
    r"(?<![\u0600-\u06ff\u200c])ندار(?:د|ند|یم|ید)؛\s*",
    r"(?<![\u0600-\u06ff\u200c])نمی‌[\u0600-\u06ff\u200c]+؛\s*",
    r"(?<![\u0600-\u06ff\u200c])نکن(?:د|ند|یم|ید)؛\s*",
    r"(?<![\u0600-\u06ff\u200c])(?:نگردید|نروید|نگویید|ننویسید|ندهید|نگیرید|نیندازید|نپرسید|نیاورید|نشمارید|نگذارید|ننامید|نسپارید)؛\s*",
    r"نباید\s+[^؛.\n]{2,45}؛\s*",
    r"به‌جایِ\s+[^،؛.\n]{3,55}[،]",
    r"نه\s+از\s+[^،؛.\n]{2,40}\s+بلکه",
]

FA_AI_CLICHES = [
    r"هالهٔ ابهام",
    r"میدانِ کشمکش",
    r"بدل می‌شود",
    r"بدین‌سان",
    r"مصداقی روشن",
    r"پرده برمی‌دارد",
    r"نقشِ کلیدی",
    r"نقطهٔ عطف",
    r"لایه‌هایِ پنهان",
    r"لایهٔ پنهان",
    r"بایگانیِ زنده",
    r"پویاییِ\s+واقعی",
    r"در عمقِ",
    r"در دلِ\s+(?:زمانه|تاریخ|زندگی|فرهنگ)",
    r"از نو می‌آفریند",
    r"نشان می‌دهد که چطور",
    r"در واقع[،\s]",
    r"در حقیقت[،\s]",
    r"به بیانِ دیگر",
    r"نکتهٔ کلیدی این است",
]

FA_CALQUES = [
    r"به‌مثابه",
    r"در پرتوِ?",
    r"در مقامِ?",
    r"در جایگاهِ?",
    r"موردِ\s+\S+\s+قرار",
    r"صورت گرفت",
    r"می‌باشد",
    r"از طریقِ?",
    r"در راستایِ?",
    r"(?<![\u0600-\u06ff\u200c])و یا\b",
    r"(?<![آ-ی\u200c])توسطِ?",
    r"(?<![آا-ی\u200c])به‌طورِ?",
    r"(?<![آا-ی\u200c])به‌صورتِ?",
    r"(?<![آا-ی\u200c])به‌عنوانِ?",
    r"(?<![آا-ی\u200c])به‌شکلِ?",
    r"ایفا می‌کند",
    r"برخوردار است",
    r"فراهم می‌آورد",
]

FA_TRIAD = re.compile(
    r"[\u0600-\u06ff\u200c]{2,20}،\s+[\u0600-\u06ff\u200c]{2,20}\s+و\s+[\u0600-\u06ff\u200c]{2,20}"
)


@dataclass
class Hit:
    severity: str
    rule: str
    line: int
    snippet: str


@dataclass
class ScanReport:
    path: str
    lang: str
    word_count: int
    score: int
    counts: dict[str, int] = field(default_factory=dict)
    hits: list[Hit] = field(default_factory=list)


def detect_lang(text: str) -> str:
    fa_chars = len(re.findall(r"[\u0600-\u06ff]", text))
    en_chars = len(re.findall(r"[A-Za-z]", text))
    return "fa" if fa_chars > en_chars * 0.6 else "en"


def strip_quoted_blocks(text: str) -> str:
    """Exclude markdown fenced code blocks and direct quote fields if present."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return text


def find_prose_dashes(text: str) -> list[tuple[int, str]]:
    """Find em dashes (—) or spaced en dashes ( – ) used as prose splices.

    Ignores numeric/date/page ranges (1970–1980, pp. 1–3) and section-header
    prefix patterns like 'From the reading — ...' only when requested? No:
    in running prose, even 'From the reading —' is flagged separately if desired,
    while pure em-dashes in body text are counted.
    """
    hits = []
    for idx, line in enumerate(text.splitlines(), 1):
        # Skip pure markdown headings, horizontal rules, or markdown table separator rows
        stripped = line.strip()
        if stripped.startswith("#") or stripped in ("---", "***") or re.match(r"^\|[\s:|-]+\|$", stripped):
            continue
        prose_line = re.sub(r"`[^`\n]+`", lambda m: " " * len(m.group(0)), line)
        for m in re.finditer(r"(?:\u2014|\s\u2013\s|--)", prose_line):
            # Skip date/numeric ranges with spaced en-dash like 'Dec 28, 2026 – Feb 15, 2027' or '7 Dey – 26 Bahman'
            if m.group(0) == " \u2013 ":
                before = line[max(0, m.start() - 12) : m.start()]
                after = line[m.end() : min(len(line), m.end() + 14)]
                if re.search(r"(?:\d|Dey|Bahman|Jan|Feb|Dec|Mon|Sat)$", before) or re.match(r"^(?:\d|Jan|Feb|Dec|Bahman)", after):
                    continue
            ctx = line[max(0, m.start() - 25) : min(len(line), m.end() + 25)]
            hits.append((idx, ctx.strip()))
    return hits


def scan_english(text: str, path: str, context: str) -> ScanReport:
    clean = strip_quoted_blocks(text)
    words = len(re.findall(r"\b\w+\b", clean))
    hits: list[Hit] = []
    counts: Counter[str] = Counter()
    lines = clean.splitlines()

    def scan_regex_list(patterns: list[str], severity: str, rule: str, exempt: set[str] | None = None):
        for pat in patterns:
            rx = re.compile(pat, re.I)
            for idx, line in enumerate(lines, 1):
                for m in rx.finditer(line):
                    tok = m.group(0).lower().strip()
                    if exempt and tok in exempt:
                        continue
                    counts[rule] += 1
                    ctx = line[max(0, m.start() - 30) : min(len(line), m.end() + 35)].strip()
                    hits.append(Hit(severity, rule, idx, ctx))

    scan_regex_list(EN_CRITICAL_PHRASES, "CRITICAL", "critical-phrase")
    exempt = ACADEMIC_EXEMPT if context in ("academic", "humanities") else set()
    scan_regex_list(EN_AI_VOCAB_2023_2026, "MAJOR", "ai-vocab", exempt=exempt)
    scan_regex_list(EN_NEG_PARALLEL, "MAJOR", "negative-parallelism")
    scan_regex_list(EN_ING_TAILS, "MAJOR", "shallow-ing-tail")
    scan_regex_list(EN_CONCLUSIONS, "MAJOR", "ai-conclusion")
    scan_regex_list(EN_SPOONFEEDING, "MAJOR", "spoonfeeding-exposition")
    scan_regex_list(EN_FALSE_RANGE, "MINOR", "false-range")

    # Reinhart et al. (PNAS 2025): present participial clauses (2-5x) & nominalization density (1.5-2x)
    part_count = len(EN_PARTICIPIAL.findall(clean))
    nom_count = len(EN_NOMINALIZATION.findall(clean))
    k_raw = max(words / 1000.0, 0.4)
    part_per_1k = part_count / k_raw
    nom_per_1k = nom_count / k_raw
    if part_per_1k > 14.0:
        counts["excess-participial-per-1k"] = int(round(part_per_1k))
    if nom_per_1k > 65.0:
        counts["excess-nominalization-per-1k"] = int(round(nom_per_1k))

    dash_hits = find_prose_dashes(clean)
    counts["em-dash"] = len(dash_hits)
    for idx, ctx in dash_hits[:20]:
        hits.append(Hit("MAJOR", "em-dash", idx, ctx))

    triad_hits = []
    for idx, line in enumerate(lines, 1):
        for m in EN_TRIAD.finditer(line):
            triad_hits.append((idx, m.group(0)))
    counts["triad"] = len(triad_hits)
    for idx, ctx in triad_hits[:10]:
        hits.append(Hit("MINOR", "triad", idx, ctx))

    bold_labels = re.findall(r"\*\*[^*\n]{4,80}:\*\*", clean)
    counts["bold-colon-label"] = len(bold_labels)

    # Rhythm check: 3+ consecutive sentences in same length bucket (S<=8, M<=20, L>20)
    sents = [s.strip() for s in re.split(r"[.!?]+", clean) if len(s.split()) >= 3]
    buckets = ["S" if len(s.split()) <= 8 else ("M" if len(s.split()) <= 20 else "L") for s in sents]
    mono_runs = 0
    for i in range(len(buckets) - 3):
        if buckets[i] == buckets[i + 1] == buckets[i + 2] == buckets[i + 3]:
            mono_runs += 1
    counts["rhythm-monotony-runs"] = mono_runs

    # Shaib et al. (EMNLP 2024) & Russell et al. (ACL 2025): 3+ consecutive identical sentence openers
    openers = [re.sub(r"^[^a-zA-Z]+", "", s).split()[0].lower() for s in sents if re.sub(r"^[^a-zA-Z]+", "", s).split()]
    opener_runs = 0
    for i in range(len(openers) - 2):
        if openers[i] == openers[i + 1] == openers[i + 2]:
            opener_runs += 1
    counts["opener-template-runs"] = opener_runs

    # Normalize score per 1,000 words so long books and short memos score fairly
    k = max(words / 1000.0, 0.4)
    score = 0.0
    score += (counts["critical-phrase"] / k) * 18.0
    score += (counts["em-dash"] / k) * 4.5
    score += (counts["negative-parallelism"] / k) * 7.5
    score += (counts["ai-vocab"] / k) * 3.5
    score += (counts["shallow-ing-tail"] / k) * 6.0
    score += (counts["ai-conclusion"] / k) * 10.0
    score += (counts["spoonfeeding-exposition"] / k) * 5.0
    score += max(0.0, part_per_1k - 14.0) * 0.8
    score += max(0.0, (counts["opener-template-runs"] / k) - 1.0) * 3.5
    score += max(0.0, (counts["triad"] / k) - 2.0) * 2.5
    score += max(0.0, (counts["false-range"] / k) - 1.0) * 3.0
    score += max(0.0, (counts["rhythm-monotony-runs"] / k) - 3.0) * 1.5
    score_int = min(100, int(round(score)))

    return ScanReport(path=path, lang="en", word_count=words, score=score_int, counts=dict(counts), hits=hits)


def scan_persian(text: str, path: str, context: str) -> ScanReport:
    clean = strip_quoted_blocks(text)
    words = len(clean.split())
    hits: list[Hit] = []
    counts: Counter[str] = Counter()
    lines = clean.splitlines()

    def scan_regex_list(patterns: list[str], severity: str, rule: str):
        for pat in patterns:
            rx = re.compile(pat)
            for idx, line in enumerate(lines, 1):
                for m in rx.finditer(line):
                    counts[rule] += 1
                    ctx = line[max(0, m.start() - 25) : min(len(line), m.end() + 30)].strip()
                    hits.append(Hit(severity, rule, idx, ctx))

    scan_regex_list(FA_CALQUES, "CRITICAL", "fa-calque")
    scan_regex_list(FA_AI_CLICHES, "MAJOR", "fa-ai-cliche")
    scan_regex_list(FA_NEG_PARALLEL, "MAJOR", "fa-negative-parallelism")
    scan_regex_list(FA_SPOONFEEDING, "MAJOR", "fa-spoonfeeding")

    dash_hits = find_prose_dashes(clean)
    counts["em-dash"] = len(dash_hits)
    for idx, ctx in dash_hits[:20]:
        hits.append(Hit("MAJOR", "em-dash", idx, ctx))

    triad_hits = []
    for idx, line in enumerate(lines, 1):
        for m in FA_TRIAD.finditer(line):
            triad_hits.append((idx, m.group(0)))
    counts["triad"] = len(triad_hits)
    for idx, ctx in triad_hits[:10]:
        hits.append(Hit("MINOR", "triad", idx, ctx))

    bold_labels = re.findall(r"\*\*[^*\n]{4,80}:\*\*", clean)
    counts["bold-colon-label"] = len(bold_labels)

    k = max(words / 1000.0, 0.4)
    score = 0.0
    score += (counts["fa-calque"] / k) * 14.0
    score += (counts["fa-ai-cliche"] / k) * 9.0
    score += (counts["fa-negative-parallelism"] / k) * 8.0
    score += (counts["fa-spoonfeeding"] / k) * 5.0
    score += (counts["em-dash"] / k) * 6.0
    score += max(0.0, (counts["triad"] / k) - 2.5) * 2.5
    score_int = min(100, int(round(score)))

    return ScanReport(path=path, lang="fa", word_count=words, score=score_int, counts=dict(counts), hits=hits)


def scan_file(path: Path, lang: str, context: str) -> ScanReport:
    text = path.read_text(encoding="utf-8", errors="replace")
    detected = detect_lang(text) if lang == "auto" else lang
    if detected == "fa":
        return scan_persian(text, str(path), context)
    return scan_english(text, str(path), context)


def main() -> int:
    ap = argparse.ArgumentParser(description="Bilingual (EN/FA) deterministic AI-slop scanner.")
    ap.add_argument("paths", nargs="*", help="Files or directories to scan (reads stdin if omitted)")
    ap.add_argument("--lang", choices=["auto", "en", "fa"], default="auto")
    ap.add_argument("--context", choices=["academic", "humanities", "general"], default="academic")
    ap.add_argument("--threshold", type=int, default=25, help="Fail threshold (0-100, default 25)")
    ap.add_argument("--max-examples", type=int, default=12)
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args()

    reports: list[ScanReport] = []
    if not args.paths:
        text = sys.stdin.read()
        lang = detect_lang(text) if args.lang == "auto" else args.lang
        reports.append(
            scan_persian(text, "<stdin>", args.context)
            if lang == "fa"
            else scan_english(text, "<stdin>", args.context)
        )
    else:
        files: list[Path] = []
        for raw in args.paths:
            p = Path(raw)
            if p.is_dir():
                for ext in ("*.md", "*.txt"):
                    files.extend(sorted(p.rglob(ext)))
            elif p.is_file():
                files.append(p)
        for f in files:
            reports.append(scan_file(f, args.lang, args.context))

    failed = False
    if args.as_json:
        out = [
            {
                "path": r.path,
                "lang": r.lang,
                "word_count": r.word_count,
                "score": r.score,
                "status": "FAIL" if r.score >= args.threshold else "PASS",
                "counts": r.counts,
                "sample_hits": [h.__dict__ for h in r.hits[: args.max_examples]],
            }
            for r in reports
        ]
        print(json.dumps(out, ensure_ascii=False, indent=2))
        failed = any(r.score >= args.threshold for r in reports)
    else:
        for r in reports:
            status = "FAIL" if r.score >= args.threshold else "PASS"
            if status == "FAIL":
                failed = True
            summary = " ".join(f"{k}={v}" for k, v in sorted(r.counts.items()) if v)
            print(f"[{status:4s}] {r.score:3d}/100 ({r.lang}, {r.word_count}w) {r.path}")
            if summary:
                print(f"       counts: {summary}")
            for h in r.hits[: args.max_examples]:
                print(f"       L{h.line:<4d} [{h.severity:8s}] {h.rule}: {h.snippet}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
