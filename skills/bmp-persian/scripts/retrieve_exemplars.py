#!/usr/bin/env python3
"""Dynamic Style Exemplar Retriever & Local Bank Manager for BMP Persian Translation.

Analyzes an English chapter or passage to detect structural translation traps
(long periodic clauses, dialogue tags, indirect speech, passive voice,
participial wedges, satirical register collision, English-locked metaphors, etc.)
and retrieves the top-K master-calibrated EN -> Bad AI FA -> Master FA exemplars
from the Three-Pole Literary Persian Compass bank.

Usage:
  # Retrieve top 5 exemplars for an English chapter:
  python3 retrieve_exemplars.py retrieve --input CH01_English.md --pole auto -k 5

  # Validate that every exemplar in the bank passes audit_persian.py cleanly:
  python3 retrieve_exemplars.py validate

  # Mine approved/frozen BMP chapter blocks into a private local exemplar bank:
  python3 retrieve_exemplars.py ingest-approved --en CH01_English.md --fa CH01_Persian.md \
      --out ./exemplars_local.jsonl --pole kinetic_narrative --blocks CH01_P001,CH01_P004
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPTS_DIR.parent
DEFAULT_BANK = SKILL_ROOT / "exemplars" / "style_exemplars.jsonl"

POLE_ALIASES = {
    "kinetic": "kinetic_narrative",
    "kinetic_narrative": "kinetic_narrative",
    "daryabandari": "kinetic_narrative",
    "ragtime": "kinetic_narrative",
    "periodic": "layered_periodic",
    "layered_periodic": "layered_periodic",
    "sahabi": "layered_periodic",
    "proust": "layered_periodic",
    "essay": "layered_periodic",
    "academic": "layered_periodic",
    "satire": "deadpan_satire",
    "deadpan_satire": "deadpan_satire",
    "comedy": "deadpan_satire",
    "cuppy": "deadpan_satire",
    "auto": "auto",
    "hybrid": "auto",
}

# Structural English trap detectors -> maps detected trap tags with weights
EN_TRAP_DETECTORS: list[tuple[str, re.Pattern[str], float, list[str]]] = [
    (
        "dialogue_tag",
        re.compile(r'["“][^"”]{4,}["”]\s*,?\s*(?:he|she|they|[A-Z][a-z]+)\s+(?:said|replied|asked|snapped|muttered|whispered|murmured|sighed|added|cried)\b'),
        4.5,
        ["dialogue_tag", "post_posed_tag", "register_switch", "mid_speech_interruption"],
    ),
    (
        "post_posed_thought_tag",
        re.compile(r',\s*(?:he|she|they)\s+(?:thought|wondered|told\s+(?:him|her)self)\b', re.I),
        5.0,
        ["post_posed_thought_tag", "sov_syntax"],
    ),
    (
        "indirect_speech",
        re.compile(r'\b(?:said|claimed|insisted|admitted|declared|told\s+\w+|argued|maintained)\s+that\b', re.I),
        4.0,
        ["indirect_speech", "false_colon", "backshift_tense"],
    ),
    (
        "passive_voice",
        re.compile(r'\b(?:was|were|been)\s+(?:arrested|sent|taken|shipped|stripped|ordered|told|forced|given|named|appointed|built|drafted|done|made|killed|found)\b', re.I),
        3.0,
        ["impersonal_plural", "passive_voice"],
    ),
    (
        "participial_wedge",
        re.compile(r',\s+(?:dipping|holding|turning|looking|smiling|carrying|leaning|folding|waiting|raising|lowering|pausing|waving|watching|staring|walking|running|taking|making|giving|having)\b', re.I),
        3.5,
        ["participial_wedge", "chained_finite_verbs", "mid_speech_interruption"],
    ),
    (
        "past_participle_absolute",
        re.compile(r'\b(?:before\s+I\s+had|hardly\s+had|scarcely\s+had|without\s+having|even\s+before)\b', re.I),
        4.0,
        ["past_participle_absolute", "temporal_clause"],
    ),
    (
        "em_dash_parenthetical",
        re.compile(r'(?:—|--|\([^)]{12,}\))'),
        3.0,
        ["parenthetical_decongestion", "em_dash_parity"],
    ),
    (
        "comparative_essay",
        re.compile(r'\b(?:more\s+than|rather\s+than|less\s+a\b|not\s+so\s+much|instead\s+of)\b', re.I),
        3.5,
        ["comparative_essay", "bish_az_anke", "anti_slop"],
    ),
    (
        "unit_fidelity",
        re.compile(r'\b(?:\d+|ten|twenty|thirty|forty|fifty|hundred)\s+(?:miles?|yards?|feet|foot|inches?|pounds?)\b|\$\d+', re.I),
        3.5,
        ["unit_fidelity", "coordinated_ke"],
    ),
    (
        "metaphor_transcreation",
        re.compile(r'\b(?:electric|magnetic|in\s+(?:her|his|their|my)\s+own\s+skin|charged\s+air|spark\s+between)\b', re.I),
        5.0,
        ["metaphor_transcreation", "english_imagery", "anti_calque"],
    ),
    (
        "complex_predicate_traps",
        re.compile(r'\b(?:called\s+(?:my|his|her|their)\s+name|smelled\b|conducted\s+an?\s+\w+|performed\s+an?\s+\w+|carried\s+out\s+an?\s+\w+|made\s+a\s+note)\b', re.I),
        4.5,
        ["complex_predicate", "buye_shenidan", "seda_zadan", "anjam_calque", "concrete_verb"],
    ),
    (
        "satire_register_collision",
        re.compile(r'\b(?:meanwhile|in\s+the\s+meantime|chronicler|historians?|dynast(?:y|ic)|emperor|committee|deliberation|officially\s+resolved|silent\s+letter|unfortunately|shortly\s+thereafter|in\s+short)\b', re.I),
        3.5,
        ["register_collision", "mock_classical", "deadpan_satire", "bureaucratic_irony", "anticlimax_sov", "footnote_voice", "comic_banter"],
    ),
    (
        "conspiratorial_reader",
        re.compile(r'\b(?:believe\s+it\s+or\s+not|between\s+us|if\s+you\s+ask\s+me|don\'t\s+give\s+me|let\s+me\s+finish|to\s+spare\s+you|whoever\s+disagrees)\b', re.I),
        4.5,
        ["conspiratorial_reader", "direct_address", "comic_timing", "discourse_particles"],
    ),
    (
        "pun_wordplay",
        re.compile(r'\b(?:silent\s+letter|play\s+on\s+words|pun\b|spelled|pronounced|remarkably\s+quiet)\b', re.I),
        4.5,
        ["pun_transcreation", "wordplay"],
    ),
    (
        "suspense_staccato",
        re.compile(r'\b(?:rapped|knocked|nobody\s+came|no\s+one\s+answered|only\s+the\s+wind|footsteps|darkness|shutters)\b', re.I),
        3.0,
        ["suspense_staccato", "asyndeton"],
    ),
]

EN_TOKEN_RE = re.compile(r"[a-zA-Z']{3,}")
BLOCK_HEADER_RE = re.compile(r"^\s*\[([A-Za-z0-9_.-]+)\]\s*(.*)$")


def load_audit_persian() -> Any:
    candidates = [
        SKILL_ROOT.parent / "natural-persian-prose" / "scripts" / "audit_persian.py",
    ]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("audit_persian", str(path))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                sys.modules["audit_persian"] = mod
                spec.loader.exec_module(mod)
                return mod
    return None


def load_bank(paths: list[Path]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for p in paths:
        if not p.is_file():
            continue
        for lineno, raw in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            raw = raw.strip()
            if not raw or raw.startswith("#"):
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON in {p}:{lineno}: {e}") from e
            eid = str(obj.get("id", f"{p.stem}_{lineno}"))
            if eid in seen_ids:
                eid = f"{eid}_{p.stem}"
            seen_ids.add(eid)
            obj["id"] = eid
            obj["_source_bank"] = p.name
            records.append(obj)
    return records


def detect_english_features(text: str) -> dict[str, Any]:
    """Analyze an English passage or chapter for structural traps and sentence geometry."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    word_counts = [len(s.split()) for s in sentences] or [0]
    avg_len = sum(word_counts) / max(len(word_counts), 1)
    max_len = max(word_counts)
    long_sentences = sum(1 for c in word_counts if c >= 32)

    trap_scores: Counter[str] = Counter()
    detected_labels: list[str] = []

    for label, rx, weight, tags in EN_TRAP_DETECTORS:
        hits = len(rx.findall(text))
        if hits > 0:
            detected_labels.append(f"{label}({hits})")
            boost = weight * (1.0 + math.log1p(hits - 1))
            for t in tags:
                trap_scores[t] += boost

    # Long periodic sentence / heavy-NP shift detection
    rel_clause_hits = len(re.findall(r"\b(?:which|whose|whom|that\s+had|in\s+which|where\s+the)\b", text, re.I))
    if long_sentences > 0 or rel_clause_hits >= 2:
        detected_labels.append(f"long_periodic(long={long_sentences},rel={rel_clause_hits})")
        trap_scores["heavy_np_shift"] += 3.5 + long_sentences * 1.2
        trap_scores["long_sentence"] += 3.0 + long_sentences
        trap_scores["double_ke"] += 2.5 + rel_clause_hits * 0.5
        trap_scores["coordinated_ke"] += 2.0

    # Enclitic velocity detection (dense object pronouns in one sentence)
    enclitic_sentences = sum(
        1 for s in sentences if len(re.findall(r"\b(?:him|her|them)\b", s, re.I)) >= 3
    )
    if enclitic_sentences > 0:
        detected_labels.append(f"object_pronoun_chain({enclitic_sentences})")
        trap_scores["enclitic_velocity"] += 4.0 * enclitic_sentences
        trap_scores["object_pronoun_chain"] += 3.5 * enclitic_sentences

    # Abstract nominalization / light-verb detection
    abstract_hits = len(re.findall(r"\b(?:sense\s+of|was\s+not\s+without|began\s+to|started\s+to)\b", text, re.I))
    if abstract_hits > 0:
        detected_labels.append(f"abstract_nominalization({abstract_hits})")
        trap_scores["atomic_verb"] += 3.5 * abstract_hits
        trap_scores["abstract_noun"] += 3.0 * abstract_hits

    return {
        "sentence_count": len(sentences),
        "avg_sentence_words": round(avg_len, 1),
        "max_sentence_words": max_len,
        "long_sentences": long_sentences,
        "detected_labels": detected_labels,
        "trap_scores": dict(trap_scores),
    }


def retrieve_top_k(
    text: str,
    bank: list[dict[str, Any]],
    pole: str = "auto",
    k: int = 5,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    features = detect_english_features(text)
    trap_scores: dict[str, float] = features["trap_scores"]
    low_text = text.lower()
    query_tokens = Counter(EN_TOKEN_RE.findall(low_text))

    # Compute simple IDF across bank source_en + triggers
    doc_freq: Counter[str] = Counter()
    doc_tokens: list[set[str]] = []
    for rec in bank:
        bag = set(EN_TOKEN_RE.findall((rec.get("source_en", "") + " " + " ".join(rec.get("triggers", []))).lower()))
        doc_tokens.append(bag)
        for tok in bag:
            doc_freq[tok] += 1
    n_docs = max(len(bank), 1)

    canonical_pole = POLE_ALIASES.get(pole.lower(), "auto")
    scored: list[tuple[float, dict[str, Any], list[str]]] = []

    for rec, bag in zip(bank, doc_tokens):
        score = 0.0
        reasons: list[str] = []

        # 1. Structural trap matches
        matched_traps = []
        for t in rec.get("traps", []):
            if t in trap_scores:
                score += trap_scores[t]
                matched_traps.append(t)
        if matched_traps:
            reasons.append("traps:" + ",".join(matched_traps[:3]))

        # 2. Explicit trigger phrase matches
        matched_triggers = [
            tr for tr in rec.get("triggers", []) if tr and tr.lower() in low_text
        ]
        if matched_triggers:
            score += 2.2 * min(len(matched_triggers), 3)
            reasons.append("cues:" + ",".join(matched_triggers[:3]))

        # 3. Lightweight BM25/TF-IDF overlap on English tokens
        lex_score = 0.0
        for tok, qtf in query_tokens.items():
            if tok in bag:
                idf = math.log((n_docs + 1.0) / (doc_freq[tok] + 0.5)) + 0.5
                lex_score += min(qtf, 3) * idf * 0.35
        score += min(lex_score, 4.0)

        # 4. Pole preference (gentle boost, never blinds a direct trap match)
        if canonical_pole != "auto" and rec.get("pole") == canonical_pole:
            score += 2.5
            reasons.append(f"pole:{canonical_pole}")
        elif canonical_pole == "auto":
            # Infer slight preference from sentence geometry
            if features["avg_sentence_words"] >= 28 and rec.get("pole") == "layered_periodic":
                score += 1.0
            elif features["avg_sentence_words"] <= 18 and rec.get("pole") == "kinetic_narrative":
                score += 1.0

        scored.append((score, rec, reasons))

    # Greedy diversity-aware top-K selection (avoid returning duplicates of the exact same trap)
    selected: list[dict[str, Any]] = []
    used_primary_traps: Counter[str] = Counter()
    remaining = list(scored)

    for _ in range(min(k, len(remaining))):
        best_idx = 0
        best_adj = -1e9
        for idx, (base_score, rec, _reasons) in enumerate(remaining):
            primary_trap = (rec.get("traps") or ["general"])[0]
            penalty = used_primary_traps[primary_trap] * 2.5
            adj = base_score - penalty
            if adj > best_adj:
                best_adj = adj
                best_idx = idx
        base_score, rec, reasons = remaining.pop(best_idx)
        primary_trap = (rec.get("traps") or ["general"])[0]
        used_primary_traps[primary_trap] += 1
        item = dict(rec)
        item["_score"] = round(base_score, 2)
        item["_reasons"] = reasons
        selected.append(item)

    return features, selected


def format_markdown_brief(
    features: dict[str, Any],
    selected: list[dict[str, Any]],
    pole: str,
) -> str:
    lines = [
        "## Dynamic Chapter Style Exemplars (Injected Before Drafting)",
        f"- **Target Pole:** `{pole}` | **Sentences:** `{features['sentence_count']}` (avg `{features['avg_sentence_words']}` words, max `{features['max_sentence_words']}` words)",
        f"- **Detected English Traps:** {', '.join(features['detected_labels']) if features['detected_labels'] else 'general narrative flow'}",
        "",
    ]
    for idx, ex in enumerate(selected, 1):
        why_tags = " | ".join(ex.get("_reasons", [])) or ex.get("pole", "")
        lines.extend([
            f"### {idx}. [{ex['id']}] {ex['pole']} ({why_tags})",
            f"- **EN:** {ex['source_en']}",
            f"- **Avoid (AI Calque):** {ex['bad_fa']}",
            f"- **Target (Master Persian):** {ex['good_fa']}",
            f"- **Mechanism:** {ex['why']}",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def parse_blocks(md_text: str) -> dict[str, str]:
    blocks: dict[str, list[str]] = {}
    cur_id: str | None = None
    for line in md_text.splitlines():
        m = BLOCK_HEADER_RE.match(line)
        if m:
            cur_id = m.group(1)
            blocks[cur_id] = [m.group(2)] if m.group(2).strip() else []
        elif cur_id is not None:
            if line.strip() or blocks[cur_id]:
                blocks[cur_id].append(line)
    return {bid: "\n".join(lines).strip() for bid, lines in blocks.items() if "\n".join(lines).strip()}


def cmd_validate(args: argparse.Namespace) -> int:
    banks = [args.bank] + (args.extra_bank or [])
    records = load_bank(banks)
    if not records:
        print("FAIL: No exemplars found.", file=sys.stderr)
        return 1

    ap = load_audit_persian()
    if ap is None:
        print("FAIL: audit_persian.py could not be loaded.", file=sys.stderr)
        return 1

    failures: list[str] = []
    required_keys = ("id", "pole", "traps", "source_en", "bad_fa", "good_fa", "why")
    for rec in records:
        for k in required_keys:
            if not rec.get(k):
                failures.append(f"{rec.get('id')}: missing required field '{k}'")
        res = ap.audit_text(rec.get("good_fa", ""), rec["id"])
        for f in res.findings:
            failures.append(f"{rec['id']} good_fa [{f.severity}:{f.rule}]: {f.message} ({f.snippet})")

    print(f"Validated {len(records)} exemplars across {len(banks)} bank(s).")
    if failures:
        print("EXEMPLAR BANK VALIDATION: FAIL")
        for fl in failures:
            print(f"  - {fl}")
        return 1
    print("EXEMPLAR BANK VALIDATION: PASS (0 errors, 0 syntax warnings on all target exemplars)")
    return 0


def cmd_retrieve(args: argparse.Namespace) -> int:
    if args.input:
        text = args.input.read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    pole = args.pole
    if args.book_profile and args.book_profile.is_file() and pole == "auto":
        prof = json.loads(args.book_profile.read_text(encoding="utf-8"))
        pole = prof.get("primary_pole", "auto")

    banks = [args.bank] + (args.extra_bank or [])
    bank = load_bank(banks)
    if not bank:
        print("ERROR: Exemplar bank is empty or missing.", file=sys.stderr)
        return 1

    features, selected = retrieve_top_k(text, bank, pole=pole, k=args.k)
    if args.format == "json":
        out = json.dumps({"pole": pole, "features": features, "exemplars": selected}, ensure_ascii=False, indent=2)
    else:
        out = format_markdown_brief(features, selected, pole=pole)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out, encoding="utf-8")
    else:
        print(out)
    return 0


def cmd_ingest_approved(args: argparse.Namespace) -> int:
    en_blocks = parse_blocks(args.en.read_text(encoding="utf-8"))
    fa_blocks = parse_blocks(args.fa.read_text(encoding="utf-8"))
    ap = load_audit_persian()

    wanted = [b.strip() for b in args.blocks.split(",") if b.strip()] if args.blocks else sorted(en_blocks.keys())
    pole = POLE_ALIASES.get(args.pole.lower(), "kinetic_narrative")
    added = 0
    skipped = 0
    lines_out: list[str] = []

    for bid in wanted:
        if bid not in en_blocks or bid not in fa_blocks:
            skipped += 1
            continue
        en_txt = en_blocks[bid]
        fa_txt = fa_blocks[bid]
        if len(en_txt.split()) < 12:
            skipped += 1
            continue
        if ap is not None:
            res = ap.audit_text(fa_txt, bid)
            if res.error_count > 0:
                print(f"  [SKIP] {bid}: failed audit_persian hard error check ({res.error_count} errors)", file=sys.stderr)
                skipped += 1
                continue
        feats = detect_english_features(en_txt)
        traps = sorted(feats["trap_scores"].keys(), key=lambda t: -feats["trap_scores"][t])[:4] or ["approved_house_voice"]
        rec = {
            "id": f"LOCAL_{bid}",
            "pole": pole,
            "register": args.register,
            "traps": traps,
            "triggers": list(Counter(EN_TOKEN_RE.findall(en_txt.lower())).keys())[:6],
            "source_en": en_txt,
            "bad_fa": "(N/A — approved house exemplar)",
            "good_fa": fa_txt,
            "why": args.note or f"Approved BMP house translation ({bid}).",
        }
        lines_out.append(json.dumps(rec, ensure_ascii=False))
        added += 1

    if lines_out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if args.out.exists() else "w"
        with args.out.open(mode, encoding="utf-8") as fh:
            for ln in lines_out:
                fh.write(ln + "\n")
    print(f"Ingested {added} approved block(s) into {args.out} (skipped {skipped}).")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="BMP Persian Dynamic Style Exemplar Retriever")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ret = sub.add_parser("retrieve", help="Retrieve top-K style exemplars for an English chapter/passage")
    p_ret.add_argument("--input", type=Path, help="Path to English chapter/passage file")
    p_ret.add_argument("--text", type=str, help="Inline English passage text")
    p_ret.add_argument("--pole", type=str, default="auto", help="auto|kinetic|periodic|satire")
    p_ret.add_argument("--book-profile", type=Path, help="Optional book_profile.json to read primary_pole")
    p_ret.add_argument("--bank", type=Path, default=DEFAULT_BANK, help="Primary JSONL exemplar bank")
    p_ret.add_argument("--extra-bank", type=Path, action="append", help="Additional private local JSONL bank(s)")
    p_ret.add_argument("-k", type=int, default=5, help="Number of exemplars to return")
    p_ret.add_argument("--format", choices=("md", "json"), default="md")
    p_ret.add_argument("--out", type=Path, help="Optional output file path")
    p_ret.set_defaults(func=cmd_retrieve)

    p_val = sub.add_parser("validate", help="Validate exemplar bank against audit_persian.py")
    p_val.add_argument("--bank", type=Path, default=DEFAULT_BANK)
    p_val.add_argument("--extra-bank", type=Path, action="append")
    p_val.set_defaults(func=cmd_validate)

    p_ing = sub.add_parser("ingest-approved", help="Ingest approved BMP [BLOCK_ID] pairs into a local exemplar bank")
    p_ing.add_argument("--en", type=Path, required=True, help="English [BLOCK_ID] chapter file")
    p_ing.add_argument("--fa", type=Path, required=True, help="Approved Persian [BLOCK_ID] chapter file")
    p_ing.add_argument("--out", type=Path, required=True, help="Target local JSONL file")
    p_ing.add_argument("--pole", type=str, default="kinetic_narrative")
    p_ing.add_argument("--register", type=str, default="literary_fiction")
    p_ing.add_argument("--blocks", type=str, default="", help="Comma-separated block IDs (default: all eligible)")
    p_ing.add_argument("--note", type=str, default="")
    p_ing.set_defaults(func=cmd_ingest_approved)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
