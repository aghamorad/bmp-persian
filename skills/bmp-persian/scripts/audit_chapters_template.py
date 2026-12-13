#!/usr/bin/env python3
"""Canonical BMP unified book auditor (book-agnostic, syntax-integrated).

Imports shared Persian orthography, calque, and SOV syntax rules directly from
natural-persian-prose/scripts/audit_persian.py and adds
full BMP book-level deterministic gates:
  - 1:1 block/ID parity, prompt-residue/placeholder ban
  - Book-profile-driven prose classification, calendar policy, proper-noun drift & exceptions
  - Balanced delimiter parity for (), [], «» (after stripping balanced #en[...] and {{FN_FA:...}})
  - Clause-aligned em-dash, bracket, parenthesis & exclamation parity
  - Sliding-window (3-block) length-ratio completeness (< 0.72) & short-block anti-compression
  - Bilingual head-shake parity, imperial unit fidelity, Gregorian-year lock
  - Adjacent, non-adjacent (5-word), and page-turn seam (4-word) duplicate detection
  - Exact lexical anchor-level {{FN_FA:...}} validation
  - Full Persian SOV syntax & AI-slop leak reporting (--strict-syntax turns warnings into failures)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

# Import shared canonical Persian engine relative to skill bundle
SHARED_SCRIPTS = Path(__file__).resolve().parents[2] / "natural-persian-prose" / "scripts"
if str(SHARED_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SHARED_SCRIPTS))

import audit_persian as ap  # noqa: E402

BASE_DIR = Path(__file__).resolve().parents[2]

FA_TO_EN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
FA_WORD_RE = re.compile(r"[\u0621-\u06CC\u200c\u0650\u064e\u064f\u0651]+")

DEFAULT_PROSE_PATTERNS = [
    r"^00_INTRO",
    r"^00_PROLOGUE",
    r"^00_FOREWORD",
    r"^00_PREFACE",
    r"^\d+_CH\d+",
    r"^\d+_CHAPTER",
    r"^\d+_PART",
    r"^\d+_PROLOGUE",
    r"^\d+_EPILOGUE",
    r"^\d+_CONCLUSION",
    r"^\d+_ACK",
    r"^\d+_AFTERWORD",
]
DEFAULT_NON_PROSE_HINTS = ("FRONT_MATTER", "BIBLIOGRAPHY", "CREDITS", "INDEX", "NOTES", "GLOSSARY", "COLOPHON", "TOC")

PROMPT_RESIDUE_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("placeholder_fa", re.compile(r"آمادهٔ\s+ترجمه")),
    ("prompt_residue_en", re.compile(r"\[(?:Silence Retained|EDITORIAL PLACEHOLDER|TODO|TRANSLATE(?:_HERE)?|UNTRANSLATED)\]", re.I)),
    ("stray_midword_dot", re.compile(r"[آا-ی\u200c]+\.[آا-ی\u200c]+")),
    ("en_macro_persian", re.compile(r"#en\[(?:\\.|[^\]])*[\u0600-\u06FF]")),
    ("dup_word_strict", re.compile(r"(?<!\S)(در|از|به|با|که|را|تا|یا|و|بگوییم|خودشان)\s+\1(?!\S)")),
    ("in_in_dup", re.compile(r"(?<!\S)این\s+این\u200cهمانی")),
    ("dup_phrase_2_3", re.compile(r"(?<![آا-ی\u200c])([آا-ی\u200c]{2,}\s+[آا-ی\u200c]{2,}(?:\s+[آا-ی\u200c]{2,})?)\s+\1(?![آا-ی\u200c])")),
]

# Optional inline override when copying this file directly into a project:
PROPER_NOUN_DRIFT_PATTERNS: List[Tuple[str, re.Pattern[str]]] = []


def load_book_profile(base_dir: Path) -> Dict[str, Any]:
    profile_path = base_dir / "Editorial Archive" / "Production" / "book_profile.json"
    if profile_path.is_file():
        return json.loads(profile_path.read_text(encoding="utf-8"))
    return {}


def is_prose_slug(slug: str, profile: Dict[str, Any]) -> bool:
    non_prose = set(profile.get("non_prose_slugs", []))
    if slug in non_prose:
        return False
    upper = slug.upper()
    if any(h in upper for h in DEFAULT_NON_PROSE_HINTS) and slug not in set(profile.get("prose_slugs", [])):
        return False
    patterns = profile.get("prose_slug_patterns", DEFAULT_PROSE_PATTERNS)
    return any(re.search(pat, slug, re.I) for pat in patterns)


def parse_blocks(path: Path) -> List[Tuple[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks: List[Tuple[str, str]] = []
    cur_id = None
    cur_lines: List[str] = []
    header_re = re.compile(r"^\[([A-Za-z0-9_]+)\]$")
    for line in lines:
        m = header_re.match(line.strip())
        if m:
            if cur_id is not None:
                blocks.append((cur_id, "\n".join(cur_lines).strip()))
            cur_id = m.group(1)
            cur_lines = []
        elif cur_id is not None:
            cur_lines.append(line)
    if cur_id is not None:
        blocks.append((cur_id, "\n".join(cur_lines).strip()))
    return blocks


def strip_en_and_markup(text: str) -> str:
    out = ap.strip_balanced_typst_macros(text)
    out = re.sub(r"</?u>", "", out)
    out = re.sub(r"`[^`]+`", "", out)
    out = re.sub(r"\{\{FN_FA:|\}\}", "", out)
    return out


def strip_for_parity(text: str) -> str:
    """Strip {{FN_FA:...}} and balanced #en[...]/#ebtitle[...] before counting body delimiters."""
    return ap.strip_balanced_typst_macros(ap.strip_fn_fa(text))


def count_balanced_pairs(text: str, open_ch: str, close_ch: str) -> Tuple[int, bool]:
    """Count balanced delimiter pairs (handling nesting) and report whether balanced."""
    depth = 0
    pairs = 0
    balanced = True
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            if depth > 0:
                depth -= 1
                pairs += 1
            else:
                balanced = False
        i += 1
    if depth != 0:
        balanced = False
    return pairs, balanced


def normalize_digits(text: str) -> str:
    return text.translate(FA_TO_EN_DIGITS)


def en_has_repeated_phrase(en_text: str) -> bool:
    low = en_text.lower()
    if re.search(r"\b(\w+)\s+by\s+\1\s+by\s+\1\b", low):
        return True
    if re.search(r"\b(\w+\s+\w+(?:\s+\w+)?)\s+\1\b", low):
        return True
    return False


def find_nonadjacent_dups(en_clean: str, cur_clean: str) -> List[str]:
    if en_has_repeated_phrase(en_clean):
        return []
    words = FA_WORD_RE.findall(strip_en_and_markup(cur_clean))
    if len(words) < 10:
        return []
    seen: Dict[str, int] = {}
    dups: List[str] = []
    for i in range(len(words) - 4):
        gram_words = words[i : i + 5]
        gram = " ".join(gram_words)
        if sum(1 for w in gram_words if len(w) >= 3) < 2 or len(gram) < 22:
            continue
        if gram in seen and 5 <= (i - seen[gram]) <= 20:
            dups.append(gram)
        elif gram not in seen:
            seen[gram] = i
    return dups


def find_seam_dup(prev_body: str, cur_body: str) -> str | None:
    w_prev = FA_WORD_RE.findall(strip_en_and_markup(ap.strip_fn_fa(prev_body)))
    w_cur = FA_WORD_RE.findall(strip_en_and_markup(ap.strip_fn_fa(cur_body)))
    for k in (7, 6, 5, 4):
        if len(w_prev) >= k and len(w_cur) >= k and w_prev[-k:] == w_cur[:k]:
            return " ".join(w_cur[:k])
    return None


def check_bad_scripts(text: str) -> List[str]:
    bad: List[str] = []
    for ch in text:
        if ord(ch) > 127:
            if ch in ("\u064a", "\u0643", "\u0629") or (0xFB50 <= ord(ch) <= 0xFEFF):
                bad.append(f"{ch}(ARABIC_VARIANT_OR_PRES_FORM)")
                continue
            name = unicodedata.name(ch, "")
            if not any(
                k in name
                for k in (
                    "ARABIC", "EXTENDED ARABIC", "ZERO WIDTH", "LEFT-TO-RIGHT", "RIGHT-TO-LEFT",
                    "WORD JOINER", "QUOTATION", "DASH", "HYPHEN", "APOSTROPHE", "ELLIPSIS",
                    "LATIN", "GREEK", "HEBREW", "MULTIPLICATION", "COPYRIGHT", "DEGREE",
                    "BULLET", "NO-BREAK", "ARROW",
                )
            ):
                bad.append(f"{ch}({name})")
    return bad


def check_orthography_and_punctuation(text: str, check_tashdid: bool = True) -> List[str]:
    header_re = re.compile(r"^\[([A-Za-z0-9_]+)\]$")
    lines = [l for l in text.splitlines() if not header_re.match(l.strip()) and not re.match(r"^[IVX]+$", l.strip())]
    raw_joined = "\n".join(lines)
    cleaned = strip_en_and_markup(raw_joined)
    cleaned_no_gloss = cleaned.replace("[GLOSS_OMITTED]", "")
    issues: List[str] = []
    checks = [
        ("null_or_ctrl_char", r"[\x00-\x08\x0b\x0c\x0e-\x1f]"),
        ("en_comma", r","),
        ("en_semi", r";"),
        ("en_qmark", r"\?"),
        ("en_pct", r"%"),
        ("en_quotes", r"[“”‘’\"']"),
        ("ascii_digit", r"[0-9]"),
        ("raw_latin", r"[A-Za-z]"),
        ("fa_hyphen", r"[آا-ی\u200c]-[آا-ی\u200c]"),
        ("fa_slash", r"[آا-ی]\s*/\s*[آا-ی]"),
        ("comma_ra", r"،\s*را(?=$|[\s.،؛!؟»\)\]])"),
        ("dash_ra", r"—\s*را(?=$|[\s.،؛!؟»\)\]])"),
        ("comma_dash", r"،\s*—|(?<!—)—\s*،"),
        ("spaced_mi", r"(?:^|[\s«\(\[—])(ن?می|برن?می|درن?می|فران?می|فرون?می|بازن?می)\s+[آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]"),
        ("kasreh_zwnj", r"\u0650\u200c|\u200c\u0650"),
        ("daemi_zwnj", r"دائمی\u200c"),
        ("ascii_decimal_in_fa", r"[۰-۹]+\.[۰-۹]+"),
        ("inside_guillemet_ezafe", r"[ا-ی][\u0650\u0654]»|[ا-ی][\u0650\u0654]›"),
        ("double_zwnj", r"\u200c\u200c"),
        ("zwnj_space", r"\u200c | \u200c"),
        ("double_space_fa", r"(?<=[آا-ی،؛.!؟»])  +(?=[آا-ی«])"),
        ("verb_ra", r"(?<![آا-ی\u200c])(?:بود|شد|کرده(?:‌اند|\u200cاند|\s+است)|است|اند)\s+را(?=$|[\s.،؛!؟»])"),
        ("double_excl", r"!!"),
        ("dash_period", r"—\."),
    ]
    if check_tashdid:
        checks.append(
            ("tashdid_drift", r"(?<![آا-ی\u200c])(?:حقِ|خطِ|ردِ|سدِ|حدِ|کلِ|حلِ|ضدِ)(?=\s)|(?<![آا-ی\u200c])شدت(?![آا-ی\u200c])")
        )
    for lbl, pat in checks:
        matches = re.findall(pat, cleaned_no_gloss)
        if matches:
            issues.append(f"{lbl}:{len(matches)}")
    body_only = strip_en_and_markup(ap.strip_fn_fa(raw_joined))
    nested_q = re.findall(r"«[^»]*«", body_only)
    if nested_q:
        issues.append(f"nested_guillemet:{len(nested_q)}")
    if body_only.count("«") != body_only.count("»"):
        issues.append(f"unbalanced_guillemets({body_only.count('«')}!={body_only.count('»')})")
    return issues


def build_drift_patterns(profile: Dict[str, Any]) -> List[Tuple[str, re.Pattern[str]]]:
    patterns = list(PROPER_NOUN_DRIFT_PATTERNS)
    for item in profile.get("proper_noun_drift_patterns", []):
        patterns.append((item["label"], re.compile(item["pattern"])))
    return patterns


def build_exception_set(profile: Dict[str, Any]) -> Set[Tuple[str, str]]:
    return {(e["block_id"], e["rule"]) for e in profile.get("allow_exceptions", []) if "block_id" in e and "rule" in e}


def audit_file(
    slug: str,
    drafts_dir: Path,
    tagged_dir: Path,
    profile: Dict[str, Any],
) -> Dict[str, Any]:
    fa_path = drafts_dir / f"{slug}_Persian.md"
    en_path = tagged_dir / f"{slug}_Tagged.txt"

    fa_blocks = parse_blocks(fa_path)
    en_blocks = parse_blocks(en_path)
    fa_ids = [x[0] for x in fa_blocks]
    en_ids = [x[0] for x in en_blocks]

    fa_txt = fa_path.read_text(encoding="utf-8")
    fn_fa_cur = len(re.findall(r"\{\{FN_FA:", fa_txt))
    bt_cur = len(re.findall(r"<u>\*", fa_txt))

    en_map = dict(en_blocks)
    drift_patterns = build_drift_patterns(profile)
    exceptions = build_exception_set(profile)
    calendar_policy = profile.get("calendar_policy", "gregorian_lock")

    hard_calques: List[Tuple[str, str]] = []
    syntax_warns: List[Tuple[str, str]] = []

    for idx, (bid, cur_body) in enumerate(fa_blocks):
        en_clean = en_map.get(bid, "").strip()
        scan_block = ap.strip_fn_fa(cur_body)

        # 1. Shared Persian engine: errors + calques + syntax warnings
        shared_hard, shared_syntax = ap.scan_block_rules(scan_block, include_errors=True, include_calques=True, include_syntax=True)
        for lbl, ctx, _msg in shared_hard:
            # Skip orthography rules already counted globally to avoid double-reporting,
            # keeping complex-predicate / speech-colon / crying / calque hits per-block
            if lbl in {
                "arabic_yeh", "arabic_kaf", "arabic_teh_marbuta", "presentation_form",
                "comma_ra", "dash_ra", "comma_dash", "spaced_mi", "kasreh_zwnj",
                "daemi_zwnj", "double_zwnj", "zwnj_space", "inside_guillemet_ezafe",
                "ascii_decimal_in_fa", "ascii_comma_in_fa", "ascii_semicolon_in_fa",
                "ascii_qmark_in_fa", "english_curly_quotes_in_fa", "double_excl",
                "dash_period", "verb_ra",
            }:
                continue
            if (bid, lbl) not in exceptions:
                hard_calques.append((lbl, f"{bid}: {ctx}"))

        for lbl, ctx, msg in shared_syntax:
            if (bid, lbl) not in exceptions:
                syntax_warns.append((lbl, f"{bid}: {ctx} [{msg}]"))

        # 2. BMP prompt-residue, duplicate & proper-noun drift rules
        for lbl, pat in PROMPT_RESIDUE_PATTERNS + drift_patterns:
            target_text = cur_body if lbl == "en_macro_persian" else scan_block
            for m in pat.finditer(target_text):
                if lbl == "dup_phrase_2_3" and en_has_repeated_phrase(en_clean):
                    continue
                if (bid, lbl) in exceptions:
                    continue
                ctx = target_text[max(0, m.start() - 18) : min(len(target_text), m.end() + 18)].replace("\n", " ")
                hard_calques.append((lbl, f"{bid}: {ctx}"))

        for dup in find_nonadjacent_dups(en_clean, scan_block):
            if (bid, "dup_phrase_nonadjacent") not in exceptions:
                hard_calques.append(("dup_phrase_nonadjacent", f"{bid}: {dup}"))
        if idx > 0:
            seam_dup = find_seam_dup(fa_blocks[idx - 1][1], cur_body)
            if seam_dup and (bid, "dup_page_turn_seam") not in exceptions:
                hard_calques.append(("dup_page_turn_seam", f"{fa_blocks[idx - 1][0]}->{bid}: {seam_dup}"))

    bad_scripts = check_bad_scripts(fa_txt)
    ortho_issues = check_orthography_and_punctuation(fa_txt, check_tashdid=profile.get("check_tashdid", True))

    missing_years: List[Tuple[str, List[str]]] = []
    latin_leaks: List[Tuple[str, List[str]]] = []
    parity_issues: List[str] = []
    completeness_warns: List[str] = []

    is_prose = is_prose_slug(slug, profile)

    for idx, (bid, cur_body) in enumerate(fa_blocks):
        en_clean = en_map.get(bid, "").strip()
        cur_clean = ap.strip_fn_fa(cur_body)
        cur_parity = strip_for_parity(cur_body)

        # Anchor-level footnote verification applies to ALL sections
        for m_fn in re.finditer(r"\{\{FN_FA:\s*(.*?)\}\}", cur_body, flags=re.S):
            if m_fn.start() == 0 and (bid, "block_start_fn") not in exceptions:
                parity_issues.append(f"{bid}:block_start_fn")
            elif m_fn.start() > 0 and cur_body[m_fn.start() - 1] == "\u0650" and (bid, "ezafe_split_fn") not in exceptions:
                parity_issues.append(f"{bid}:ezafe_split_fn")
            fn_inner = m_fn.group(1).strip()
            if fn_inner.startswith(("#en[", "#ebtitle[")) and (bid, "bare_ltr_fn") not in exceptions:
                parity_issues.append(f"{bid}:bare_ltr_fn")
            if re.search(r"#en\[(?:\\.|[^\[\]]|\[[^\]]*\])*\]\.$", fn_inner) and (bid, "bidi_trailing_dot_fn") not in exceptions:
                parity_issues.append(f"{bid}:bidi_trailing_dot_fn")

        if not is_prose or cur_clean.strip() == "[GLOSS_OMITTED]":
            continue

        # Years (respecting calendar_policy)
        if calendar_policy == "gregorian_lock":
            en_years = sorted(set(re.findall(r"\b(?:18|19|20)\d{2}\b", en_clean)))
            if en_years and (bid, "missing_year") not in exceptions:
                cur_norm = normalize_digits(cur_body)
                miss = [y for y in en_years if y not in cur_norm]
                if miss:
                    missing_years.append((bid, miss))
            if "_IMG" not in bid and (bid, "extra_unprinted_year") not in exceptions:
                cur_no_decade = re.sub(r"دههٔ\s+[۰-۹]{4}", "", cur_clean)
                fa_years = sorted(set(re.findall(r"\b(?:18|19|20)\d{2}\b", normalize_digits(cur_no_decade))))
                extra_yr = [y for y in fa_years if y not in en_clean]
                if extra_yr:
                    parity_issues.append(f"{bid}:extra_unprinted_year({extra_yr})")

        # Imperial units
        if (
            re.search(r"\bmiles?\b", en_clean, re.I)
            and not re.search(r"\b(?:km|kilomet(?:er|re)s?)\b", en_clean, re.I)
            and "کیلومتر" in cur_clean
            and (bid, "imperial_mile_metricated") not in exceptions
        ):
            parity_issues.append(f"{bid}:imperial_mile_metricated")

        # Raw Latin leaks in body prose
        lat = [
            w for w in re.findall(r"[A-Za-z]{2,}", re.sub(r"</?u>", "", cur_parity))
            if not re.match(r"^[IVXLCDM]+$", w)
        ]
        if lat and (bid, "latin_leak") not in exceptions:
            latin_leaks.append((bid, lat))

        if "_IMG" not in bid:
            # Em-dash parity
            ed = len(re.findall(r"—|\s–\s", en_clean))
            fd = len(re.findall(r"—|\s–\s", cur_parity))
            if ed != fd and (bid, "dash_parity") not in exceptions:
                parity_issues.append(f"{bid}:dash({ed}!={fd})")

            # Balanced square-bracket parity (after stripping #en[...])
            ebr, ebr_ok = count_balanced_pairs(en_clean, "[", "]")
            fbr, fbr_ok = count_balanced_pairs(cur_parity, "[", "]")
            if (ebr != fbr or not fbr_ok) and (bid, "bracket_parity") not in exceptions:
                parity_issues.append(f"{bid}:bracket(en={ebr},fa={fbr},bal={fbr_ok})")

            # Balanced parenthesis parity (after stripping #en[...])
            ep, ep_ok = count_balanced_pairs(en_clean, "(", ")")
            fp, fp_ok = count_balanced_pairs(cur_parity, "(", ")")
            if (ep != fp or not fp_ok) and (bid, "paren_parity") not in exceptions:
                parity_issues.append(f"{bid}:paren(en={ep},fa={fp},bal={fp_ok})")

            # Exclamation parity
            e_excl = en_clean.count("!")
            f_excl = cur_parity.count("!")
            if f_excl > e_excl and (bid, "excl_parity") not in exceptions:
                parity_issues.append(f"{bid}:unprinted_excl(en={e_excl},fa={f_excl})")
            if ("؟!" in cur_parity or "!؟" in cur_parity) and ("?!" not in en_clean and "!?" not in en_clean):
                parity_issues.append(f"{bid}:mixed_qmark_excl")

            # Dangling block-final colon when EN didn't end with colon
            if cur_parity.rstrip().endswith(":") and not en_clean.rstrip().endswith(":") and (bid, "dangling_colon") not in exceptions:
                parity_issues.append(f"{bid}:dangling_block_colon")

            # Bilingual head-shake parity
            if re.search(r"\b(shake|shook|shaken|shaking)\b[^.?!]{0,25}\bhead", en_clean, re.I):
                if re.search(r"(?:سر[متش]?\s+(?:را\s+)?تکان|سری\s+تکان)", cur_parity) and not re.search(
                    r"(?:به\s+دو\s+طرف|چپ[\s\u200c]*و[\s\u200c]*راست|با\s+تأسف|با\s+افسوس|تکان\u0650?\s+محکم\u0650?\s+سر|تأیید\s+و\s+رد)",
                    cur_parity,
                ) and (bid, "head_shake_ambiguous") not in exceptions:
                    parity_issues.append(f"{bid}:head_shake_ambiguous")

            # Completeness: sliding-window length ratio (< 0.72) & short-block truncation (< 0.45)
            en_len = len(en_clean)
            fa_len = len(cur_parity.strip())
            if en_len >= 120 and (fa_len / en_len) < 0.72 and (bid, "ratio_low") not in exceptions:
                # Check 3-block sliding window to spare valid SOV page-turn shifts
                win_start = max(0, idx - 1)
                win_end = min(len(fa_blocks), idx + 2)
                win_en = sum(len(en_map.get(fa_blocks[k][0], "").strip()) for k in range(win_start, win_end))
                win_fa = sum(len(strip_for_parity(fa_blocks[k][1]).strip()) for k in range(win_start, win_end))
                win_ratio = (win_fa / win_en) if win_en else 1.0
                if win_ratio < 0.78:
                    completeness_warns.append(f"{bid}:low_ratio(blk={fa_len/en_len:.2f},win={win_ratio:.2f})")
            elif 45 <= en_len < 120 and (fa_len / en_len) < 0.45 and (bid, "short_block_compression") not in exceptions:
                completeness_warns.append(f"{bid}:short_block_compressed(ratio={fa_len/en_len:.2f},en={en_len},fa={fa_len})")

    return {
        "slug": slug,
        "is_prose": is_prose,
        "blocks_cur": len(fa_blocks),
        "blocks_en": len(en_blocks),
        "id_match": fa_ids == en_ids,
        "fn_fa": fn_fa_cur,
        "btitle": bt_cur,
        "calques": hard_calques,
        "syntax_warns": syntax_warns,
        "completeness_warns": completeness_warns,
        "bad_scripts": bad_scripts,
        "ortho_issues": ortho_issues,
        "parity_issues": parity_issues,
        "latin_leaks": latin_leaks,
        "missing_years": missing_years,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Canonical BMP unified book + Persian syntax auditor.")
    parser.add_argument("--project-root", type=Path, default=None, help="Root of the BMP book project folder")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show full detail lists")
    parser.add_argument("--strict-syntax", action="store_true", help="Treat Persian syntax/completeness warnings as hard failures")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON summary")
    parser.add_argument("slugs", nargs="*", help="Optional specific section slugs")
    args = parser.parse_args()

    base_dir = (args.project_root or BASE_DIR).resolve()
    drafts_dir = base_dir / "Editorial Archive" / "Chapter Drafts"
    tagged_dir = base_dir / "Editorial Archive" / "Source" / "Tagged Source Blocks"
    notes_dir = base_dir / "Editorial Archive" / "Introduction and Notes"
    profile = load_book_profile(base_dir)

    slugs = args.slugs or sorted(p.name.replace("_Persian.md", "") for p in drafts_dir.glob("*_Persian.md"))
    total_blocks = 0
    total_violations = 0
    total_syntax_warns = 0
    report_items: List[Dict[str, Any]] = []

    for slug in slugs:
        r = audit_file(slug, drafts_dir=drafts_dir, tagged_dir=tagged_dir, profile=profile)
        report_items.append(r)
        total_blocks += r["blocks_cur"]
        v_count = (
            (0 if r["id_match"] else 1)
            + len(r["calques"])
            + len(r["bad_scripts"])
            + len(r["ortho_issues"])
            + len(r["parity_issues"])
            + len(r["latin_leaks"])
            + len(r["missing_years"])
        )
        w_count = len(r["syntax_warns"]) + len(r["completeness_warns"])
        total_violations += v_count
        total_syntax_warns += w_count

        if not args.json:
            print(
                f"{r['slug']:24s} | blocks={r['blocks_cur']}/{r['blocks_en']} id={r['id_match']} "
                f"| fn_fa={r['fn_fa']} | hard={v_count} (calq={len(r['calques'])},scr={len(r['bad_scripts'])},"
                f"orth={len(r['ortho_issues'])},par={len(r['parity_issues'])},lat={len(r['latin_leaks'])},yr={len(r['missing_years'])}) "
                f"| synWarn={len(r['syntax_warns'])} | ratioWarn={len(r['completeness_warns'])}"
            )
            limit = None if args.verbose else 5
            for lbl, ctx in r["calques"][:limit]:
                print(f"    [HARD:{lbl}] ...{ctx}...")
            for bs in r["bad_scripts"][:limit]:
                print(f"    [HARD:badScript] {bs}")
            for oi in r["ortho_issues"][:limit]:
                print(f"    [HARD:ortho] {oi}")
            for pi in r["parity_issues"][:limit]:
                print(f"    [HARD:parity] {pi}")
            for bid, ll in r["latin_leaks"][:limit]:
                print(f"    [HARD:latLeak] {bid} {ll}")
            for bid, miss in r["missing_years"][:limit]:
                print(f"    [HARD:missYr] {bid} missing={miss}")
            for lbl, ctx in r["syntax_warns"][:limit]:
                print(f"    [SYNTAX:{lbl}] {ctx}")
            for cw in r["completeness_warns"][:limit]:
                print(f"    [RATIO] {cw}")

    # Apparatus files (Master Glossary & Translator Critical Endnotes)
    apparatus_reports: List[Dict[str, Any]] = []
    for app_name in ("Master Glossary.md", "Translator Critical Endnotes.md"):
        app_path = notes_dir / app_name
        if not app_path.exists():
            continue
        app_txt = app_path.read_text(encoding="utf-8")
        scan_app = app_txt.split("## ۶. استثناهایِ بافتاری")[0] if "## ۶. استثناهایِ بافتاری" in app_txt else app_txt
        is_en_app = len(re.findall(r"[A-Za-z]", scan_app)) > len(re.findall(r"[\u0600-\u06FF]", scan_app)) * 1.5
        app_ortho = [] if is_en_app else check_orthography_and_punctuation(scan_app, check_tashdid=profile.get("check_tashdid", True))
        app_bad = check_bad_scripts(app_txt)
        app_hard, app_syn = ([], []) if is_en_app else ap.scan_block_rules(scan_app, include_errors=False, include_calques=True, include_syntax=True)
        app_pipes = [ln for ln in scan_app.splitlines() if ln.strip().startswith("|") and ln.strip().endswith("|")]
        v_app = len(app_ortho) + len(app_bad) + len(app_hard) + (1 if app_pipes else 0)
        total_violations += v_app
        total_syntax_warns += len(app_syn)
        apparatus_reports.append({
            "file": app_name,
            "hard_violations": v_app,
            "calques": len(app_hard),
            "bad_scripts": len(app_bad),
            "ortho": len(app_ortho),
            "pipe_table_lines": len(app_pipes),
            "syntax_warns": len(app_syn),
        })
        if not args.json:
            print(
                f"{app_name:24s} | apparatus=True | hard={v_app} "
                f"(calq={len(app_hard)},scr={len(app_bad)},orth={len(app_ortho)},pipes={len(app_pipes)}) "
                f"| synWarn={len(app_syn)}"
            )

    if args.json:
        print(json.dumps({
            "project_root": str(base_dir),
            "total_blocks": total_blocks,
            "total_violations": total_violations,
            "total_syntax_and_ratio_warnings": total_syntax_warns,
            "sections": report_items,
            "apparatus": apparatus_reports,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"\nTOTAL BLOCKS: {total_blocks} | HARD VIOLATIONS: {total_violations} | SYNTAX/RATIO WARNINGS: {total_syntax_warns}")

    if total_violations > 0 or (args.strict_syntax and total_syntax_warns > 0):
        sys.exit(1)


if __name__ == "__main__":
    main()
