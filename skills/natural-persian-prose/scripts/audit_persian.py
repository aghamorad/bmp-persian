#!/usr/bin/env python3
"""Zero-dependency Persian prose, syntax, orthography, and anti-calque auditor.

Checks any Persian Markdown, plain-text, or Typst body file for:
  - Unicode script leaks (Arabic ي/ك/ة, presentation forms, stray scripts)
  - Punctuation & BiDi hazards (ASCII , ; ? % quotes, ، را, — را, unbalanced «»/())
  - ZWNJ (نیم‌فاصله) & diacritic collisions (spaced می, kasreh+ZWNJ)
  - Translationese calques (توسط، موردِ...قرار، می‌باشد، صورت گرفت، شاهدِ...بود، ...)
  - English->Persian syntax leaks (post-posed dialogue tags, post-verbal tails,
    inanimate plural + plural verb warnings, predicate 'یک' calques, AI-slop pivots)

Usage:
    python3 audit_persian.py path/to/file.md
    python3 audit_persian.py path/to/dir --strict --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

ZWNJ = "\u200c"
KASREH = "\u0650"

# Strip fenced code, inline code, Markdown links/URLs, and Typst #en[...] LTR spans
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_URL_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+|file://[^)]+)\)")
RAW_URL_RE = re.compile(r"https?://\S+")
TYPST_EN_RE = re.compile(r"#(?:en|btitle|ebtitle)\[[^\]]*\]")

PERSIAN_CHAR_RE = re.compile(r"[\u0600-\u06FF\u200c]")
LATIN_LETTER_RE = re.compile(r"[A-Za-z]")

ERROR_RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("arabic_yeh", re.compile(r"\u064a"), "Use Persian ی (U+06CC) instead of Arabic ي (U+064A)."),
    ("arabic_kaf", re.compile(r"\u0643"), "Use Persian ک (U+06A9) instead of Arabic ك (U+0643)."),
    ("arabic_teh_marbuta", re.compile(r"\u0629"), "Replace Arabic ة (U+0629) with ه or ت."),
    ("presentation_form", re.compile(r"[\ufb50-\ufeff]"), "Replace Arabic presentation form with canonical Unicode."),
    ("comma_ra", re.compile(r"،\s*را(?![ا-ی\u200c])"), "Never place a comma immediately before را."),
    ("dash_ra", re.compile(r"—\s*را(?![ا-ی\u200c])"), "Never place an em-dash immediately before را."),
    ("comma_dash", re.compile(r"،\s*—|(?<!—)—\s*،"), "Avoid colliding comma and em-dash (، — or — ،)."),
    (
        "spaced_mi",
        re.compile(
            r"(?<![ا-ی\u200c])(?:ن?می|برمی|درمی|فرامی|فرومی|بازمی)\s+(?=[ا-ی]{2,})"
        ),
        "Join verbal prefix می/نمی/برمی with ZWNJ (U+200C) instead of a space.",
    ),
    ("kasreh_zwnj", re.compile(r"\u0650\u200c|\u200c\u0650"), "Do not place ZWNJ adjacent to kasreh (ِ)."),
    ("inside_guillemet_ezafe", re.compile(r"[ا-ی]\u0650»"), "Place ezafe kasreh outside closing guillemet (»ِ), not inside."),
    ("ascii_comma_in_fa", re.compile(r"[\u0600-\u06FF\u200c],(?:\s|$)"), "Use Persian comma (،) instead of ASCII comma (,)."),
    ("ascii_semicolon_in_fa", re.compile(r"[\u0600-\u06FF\u200c];(?:\s|$)"), "Use Persian semicolon (؛) instead of ASCII semicolon (;)."),
    ("ascii_qmark_in_fa", re.compile(r"[\u0600-\u06FF\u200c]\?"), "Use Persian question mark (؟) instead of ASCII '?'.") ,
    ("english_curly_quotes_in_fa", re.compile(r"[“”‘’]"), "Use Persian guillemets «...» (nested ‹...›) instead of English quotes."),
]

CALQUE_RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("tavasote", re.compile(r"(?<![ا-ی\u200c])توسط(?:\u0650|\s|$)"), "Convert توسطِ passive to active voice, 3rd-person plural, or agentless شدن."),
    ("mibashad", re.compile(r"(?<![ا-ی\u200c])می[\s\u200c]?باشد(?![ا-ی\u200c])"), "Replace bureaucratic می‌باشد with است."),
    ("va_ya", re.compile(r"(?<!\S)و یا(?!\S)"), "Replace bureaucratic و یا with یا."),
    ("morede_gharar", re.compile(r"مورد\u0650?\s+\S+\s+قرار"), "Replace موردِ...قرار گرفتن with an active Persian verb."),
    ("surat_gereft", re.compile(r"صورت\s+(?:گرفت|می\u200cگرفت|گرفته|نگرفت|نگرفته|می\u200cگیرد)"), "Replace صورت گرفت with a concrete Persian verb."),
    ("anjam_gereft", re.compile(r"انجام\s+(?:گرفت|می\u200cگرفت|گرفته|می\u200cگیرد)"), "Replace انجام گرفت with an active or specific verb."),
    ("tahte_tasir_calque", re.compile(r"تحت\u0650?\s+تأثیر\s+قرار"), "Check تحتِ تأثیر قرار گرفتن; prefer natural verbs (به دلش نشست / اثر گذاشت)."),
    ("tajrobeh_calque", re.compile(r"تجربه\s+(?:کرد|کردند|کرده|می\u200cکند|می\u200cکنند|می\u200cکرد)"), "Check تجربه کردن; prefer چشید / از سر گذراند / دچار شد."),
    ("shahed_bud", re.compile(r"شاهد\u0650?\s+\S+.*?\s+بود"), "Replace inanimate temporal subject شاهدِ ... بود with a temporal adverbial."),
    ("be_onvane_yek", re.compile(r"به[\s\u200c]?عنوان\u0650?\s+یک(?=\s)"), "Replace به‌عنوانِ یک with در کسوتِ / در مقامِ / bare predicate."),
    ("be_towre", re.compile(r"به[\s\u200c]?طور(?:\u0650|\s)"), "Replace به‌طورِ + adjective with a natural Persian adverb."),
    ("be_tarze", re.compile(r"به[\s\u200c]?طرز(?:\u0650|ی|\s)"), "Replace به‌طرزِ + adjective with a natural Persian adverb."),
    ("be_surate", re.compile(r"به[\s\u200c]?صورت(?:\u0650|\s)"), "Replace به‌صورتِ + adjective with a natural Persian adverb."),
    ("az_tariqe", re.compile(r"از\s+طریق(?:\u0650|\s)"), "Replace از طریقِ with با / از راهِ."),
    ("be_vasileye", re.compile(r"به\s+وسیلهٔ"), "Replace به وسیلهٔ with با / به دستِ."),
    ("dar_rastaye", re.compile(r"در\s+راستای(?:\u0650|\s)"), "Replace bureaucratic در راستایِ with برایِ / در جهتِ."),
    ("dar_rabete_ba", re.compile(r"در\s+رابطه\s+با"), "Replace در رابطه با with دربارهٔ."),
    ("bare_alayhe", re.compile(r"(?<![ا-ی\u200c])بر\s+علیه(?![ا-ی\u200c])"), "Replace بر علیه with علیه (never stack بر + علیه)."),
    ("ifa_naqsh", re.compile(r"ایفا(?:ی\u0650?)?\s+نقش|نقش(?:ی)?\s+.*?ایفا"), "Replace نقش ایفا کردن with نقش داشتن / کار کردن."),
    ("barkhordar", re.compile(r"برخوردار"), "Check برخوردار بود; often a calque of 'enjoyed' -> داشت / بهره‌مند بود."),
    ("kelid_khord", re.compile(r"کلید\s+خورد"), "Replace newsroom cliché کلید خورد with آغاز شد / به راه افتاد."),
    ("ragham_zad", re.compile(r"رقم\s+(?:زد|می\u200cزند|زده|بزند)"), "Check رقم زد cliché; use concrete action verb."),
    ("nemud_gardid", re.compile(r"(?<![ا-ی\u200c])(?:می\u200c)?(?:نمود|گردید)(?:ند|م|ی|یم|ید)?(?=$|[\s.،؛:!؟«»])"), "Replace archaic نمود/گردید with کرد/شد."),
    ("in_vaqeiat_calque", re.compile(r"این\s+واقعیت\s+که"), "Replace calque این واقعیت که with a direct clause."),
    ("sabab_shod_ta", re.compile(r"سبب\s+شد\s+تا|باعث\s+شد\s+تا"), "Prefer باعث شد + subjunctive without تا, or direct causative verb."),
    ("dar_hale_hazer", re.compile(r"در\s+حال\u0650?\s+حاضر"), "Prefer اکنون / حالا / امروزه over bureaucratic در حالِ حاضر."),
]

SYNTAX_AND_SLOP_WARNINGS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "post_posed_dialogue_tag",
        re.compile(r"،\s*(?:گفت|می\u200cگوید|پرسید|می\u200cپرسد|جیغ زد|جیغ می\u200cزند|داد زد|پاسخ داد|زمزمه کرد)(?:\.|!|؟|\s|$)"),
        "English-style post-posed dialogue tag; prefer pre-posed reporting verb + colon (گفت: ...).",
    ),
    (
        "post_verbal_tail",
        re.compile(r"(?<![ا-ی\u200c])(?:است|بود|بودند|شد|شدند|می\u200cشود|می\u200cکند|می\u200cکنند)\s+(?:برایِ?\s+|رو\s+به\s+)"),
        "Possible English post-verbal tail after finite verb; move purpose/complement before the verb (SOV).",
    ),
    (
        "inanimate_plural_verb",
        re.compile(
            r"(?:برگ\u200cها|سال\u200cها|روزها|ماه\u200cها|هفته\u200cها|کتاب\u200cها|واژه\u200cها|جمله\u200cها|ساختمان\u200cها|خیابان\u200cها|اتفاق\u200cها|کارها|چیزها)\s+(?:[^\n.،؛؟!]{0,35}\s+)?[ا-ی\u200c]{2,}(?:ند|اند|بودند|شدند|کردند|می\u200cکنند|می\u200cشوند)(?=$|[\s.،؛؟!])"
        ),
        "Standard Persian uses singular verbs with inanimate plural subjects (e.g. برگ‌ها ریخت, سال‌ها گذشت).",
    ),
    (
        "predicate_yek_calque",
        re.compile(r"(?<![ا-ی\u200c])یک\s+(?:معلم|پزشک|نویسنده|مورخ|استاد|دانشجو|ابزار|روش|نشانه|مسئله)\s+(?:است|بود|می\u200cشود)(?=$|[\s.،؛؟!])"),
        "English 'a/an' predicate calque; Persian predicates are usually bare (معلم است, not یک معلم است).",
    ),
    (
        "semicolon_neg_pivot",
        re.compile(r"(?<![ا-ی\u200c])(?:نیست(?:ند)?|نبود(?:ند)?|ندار(?:د|ند|یم|ید)|نمی\u200c[ا-ی\u200c]+)؛(?!\s*(?:چون|زیرا|اما|ولی|تا|اگر|هرچند|با\s+اینکه))"),
        "Possible AI-slop semicolon negative parallelism (X نیست؛ Y است). State Y directly if no contrast is needed.",
    ),
    (
        "ai_cliche_fa",
        re.compile(r"(?:هالهٔ ابهام|میدانِ کشمکش|بایگانیِ زنده|پرده برمی\u200cدارد|لایه‌هایِ پنهان|به بیانِ دیگر|این نشان می‌دهد که|در واقع،|در حقیقت،)"),
        "Common AI-slop phrase or filler transition; tighten or use plain concrete Persian.",
    ),
]


@dataclass
class Finding:
    severity: str  # ERROR, CALQUE, WARN
    rule: str
    line: int
    snippet: str
    message: str


@dataclass
class AuditResult:
    path: str
    persian_lines: int
    findings: list[Finding] = field(default_factory=list)

    @property
    def error_count(self) -> int:
        return sum(1 for f in self.findings if f.severity in {"ERROR", "CALQUE"})

    @property
    def warning_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "WARN")


def clean_line_for_persian(line: str) -> str:
    line = MD_LINK_URL_RE.sub(r"\1", line)
    line = RAW_URL_RE.sub(" ", line)
    line = INLINE_CODE_RE.sub(" ", line)
    line = TYPST_EN_RE.sub(" ", line)
    return line


def is_persian_prose_line(line: str) -> bool:
    fa_count = len(PERSIAN_CHAR_RE.findall(line))
    if fa_count < 3:
        return False
    # Skip markdown horizontal rules / pure frontmatter keys
    stripped = line.strip()
    if stripped.startswith(("---", "<!--", "//", "#let ", "#import ", "#set ", "#show ")):
        return False
    return True


def check_foreign_scripts(line: str, line_no: int) -> list[Finding]:
    findings: list[Finding] = []
    for ch in line:
        if ch.isspace() or ord(ch) < 128:
            continue
        if "\u0600" <= ch <= "\u06FF" or ch in ("\u200c", "\u200d", "\u200e", "\u200f", "\u2060", "«", "»", "‹", "›", "—", "–", "…", "٫", "٬", "٪", "،", "؛", "؟", "•", "°", "×", "→", "←", "↓", "↑", "✓", "✗"):
            continue
        name = unicodedata.name(ch, "")
        if any(tag in name for tag in ("TAMIL", "DEVANAGARI", "CYRILLIC", "CJK", "HIRAGANA", "KATAKANA", "HANGUL", "BENGALI", "THAI")):
            findings.append(
                Finding(
                    severity="ERROR",
                    rule="foreign_script_leak",
                    line=line_no,
                    snippet=repr(ch) + f" ({name})",
                    message="Unexpected non-Persian script character leaked into prose.",
                )
            )
            break
    return findings


def audit_text(text: str, path_str: str) -> AuditResult:
    # Remove fenced code blocks while preserving line numbers
    def _blank_fence(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    stripped_text = FENCE_RE.sub(_blank_fence, text)
    lines = stripped_text.splitlines()
    result = AuditResult(path=path_str, persian_lines=0)

    open_guillemets = 0
    open_parens = 0

    for idx, raw_line in enumerate(lines, 1):
        line = clean_line_for_persian(raw_line)
        if not is_persian_prose_line(line):
            continue
        result.persian_lines += 1

        open_guillemets += line.count("«") - line.count("»")
        open_parens += line.count("(") - line.count(")")

        result.findings.extend(check_foreign_scripts(line, idx))

        for rule, pat, msg in ERROR_RULES:
            for m in pat.finditer(line):
                ctx = line[max(0, m.start() - 15) : min(len(line), m.end() + 15)].strip()
                result.findings.append(Finding("ERROR", rule, idx, ctx, msg))

        for rule, pat, msg in CALQUE_RULES:
            for m in pat.finditer(line):
                ctx = line[max(0, m.start() - 15) : min(len(line), m.end() + 15)].strip()
                result.findings.append(Finding("CALQUE", rule, idx, ctx, msg))

        for rule, pat, msg in SYNTAX_AND_SLOP_WARNINGS:
            for m in pat.finditer(line):
                ctx = line[max(0, m.start() - 15) : min(len(line), m.end() + 15)].strip()
                result.findings.append(Finding("WARN", rule, idx, ctx, msg))

        # Check ASCII digits embedded directly inside Persian prose (ignoring Markdown headings/list prefixes)
        body_no_prefix = re.sub(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+\.\s+)", "", line)
        # Skip pure Latin words with digits (e.g. MI6, B2B)
        body_no_latin = re.sub(r"\b[A-Za-z][A-Za-z0-9._-]*\b", " ", body_no_prefix)
        for m in re.finditer(r"(?<![A-Za-z0-9])[0-9]+(?![A-Za-z0-9])", body_no_latin):
            ctx = body_no_latin[max(0, m.start() - 12) : min(len(body_no_latin), m.end() + 12)].strip()
            result.findings.append(
                Finding(
                    "WARN",
                    "ascii_digit_in_fa",
                    idx,
                    ctx,
                    "Use Persian digits (۰–۹) in Persian prose instead of ASCII digits.",
                )
            )

    if open_guillemets != 0:
        result.findings.append(
            Finding(
                "ERROR",
                "unbalanced_guillemets",
                len(lines),
                f"net « - » = {open_guillemets}",
                "Unbalanced Persian quotation marks («...») across the document.",
            )
        )
    if open_parens != 0:
        result.findings.append(
            Finding(
                "WARN",
                "unbalanced_parens",
                len(lines),
                f"net ( - ) = {open_parens}",
                "Unbalanced parentheses across the document.",
            )
        )

    return result


def iter_files(targets: Iterable[str]) -> list[Path]:
    out: list[Path] = []
    for t in targets:
        p = Path(t)
        if p.is_file():
            out.append(p)
        elif p.is_dir():
            for ext in ("*.md", "*.txt", "*.typ"):
                out.extend(sorted(p.rglob(ext)))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Persian prose for syntax, calque, and orthography issues.")
    parser.add_argument("paths", nargs="+", help="Files or directories to audit")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if ERROR or CALQUE findings exist")
    parser.add_argument("--fail-on-warn", action="store_true", help="Exit non-zero on WARN findings as well")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show all snippets even on clean summary")
    args = parser.parse_args()

    files = iter_files(args.paths)
    if not files:
        print("No matching .md/.txt/.typ files found.", file=sys.stderr)
        return 2

    results = [audit_text(f.read_text(encoding="utf-8", errors="replace"), str(f)) for f in files]

    if args.json:
        payload = [
            {
                "path": r.path,
                "persian_lines": r.persian_lines,
                "errors": r.error_count,
                "warnings": r.warning_count,
                "findings": [f.__dict__ for f in r.findings],
            }
            for r in results
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r.path}: {r.persian_lines} Persian lines | {r.error_count} errors/calques | {r.warning_count} warnings")
            for f in r.findings:
                if f.severity != "WARN" or args.verbose or r.warning_count <= 20:
                    print(f"  [{f.severity}] L{f.line} {f.rule}: {f.snippet} -> {f.message}")

    total_err = sum(r.error_count for r in results)
    total_warn = sum(r.warning_count for r in results)
    if args.fail_on_warn and (total_err + total_warn) > 0:
        return 1
    if args.strict and total_err > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
