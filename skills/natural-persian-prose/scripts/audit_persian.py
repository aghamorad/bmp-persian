#!/usr/bin/env python3
"""Zero-dependency canonical Persian prose, syntax, orthography, and anti-calque auditor.

Single shared linguistic engine used directly on standalone Persian docs AND imported
by bmp-master-translation/scripts/audit_chapters_template.py for BMP book builds.

Checks any Persian Markdown, plain-text, or Typst file for:
  - Unicode script leaks (Arabic ي/ك/ة, presentation forms, stray non-Persian scripts)
  - Punctuation & BiDi hazards (ASCII , ; ? % quotes, ، را, — را, ، —, unbalanced «»/())
  - ZWNJ (نیم‌فاصله) & diacritic collisions (spaced می, kasreh+ZWNJ, compound adverb drift)
  - Translationese calques, dubbing clichés & broken complex predicates
  - English->Persian syntax leaks (post-posed dialogue/thought tags, post-verbal tails,
    stranded double-که, orphaned را, inanimate plural + plural verb, predicate یک,
    AI-slop semicolon pivots, false colon before indirect speech)

Usage:
    python3 audit_persian.py path/to/file.md
    python3 audit_persian.py path/to/dir --strict --fail-on-warn --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Tuple

ZWNJ = "\u200c"
KASREH = "\u0650"

FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_URL_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+|file://[^)]+)\)")
RAW_URL_RE = re.compile(r"https?://\S+")
BLOCK_ID_LINE_RE = re.compile(r"^\s*\[[A-Za-z0-9_]+\]\s*$")

PERSIAN_CHAR_RE = re.compile(r"[\u0600-\u06FF\u200c]")


def strip_balanced_typst_macros(text: str, macro_names: tuple[str, ...] = ("en", "btitle", "ebtitle")) -> str:
    """Remove Typst inline macros like #en[...] handling nested brackets and escapes."""
    out: list[str] = []
    i = 0
    n = len(text)
    prefix_re = re.compile(r"#(?:" + "|".join(re.escape(m) for m in macro_names) + r")\[")
    while i < n:
        m = prefix_re.search(text, i)
        if not m:
            out.append(text[i:])
            break
        out.append(text[i : m.start()])
        j = m.end()
        depth = 1
        while j < n and depth > 0:
            ch = text[j]
            if ch == "\\" and j + 1 < n:
                j += 2
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
            j += 1
        # Preserve newlines inside macro so line numbers never shift
        newlines = text[m.start() : j].count("\n")
        out.append("\n" * newlines if newlines else " ")
        i = j
    return "".join(out)


def strip_fn_fa(text: str) -> str:
    """Remove {{FN_FA:...}} blocks while preserving newline count."""
    def _repl(m: re.Match[str]) -> str:
        nl = m.group(0).count("\n")
        return "\n" * nl if nl else ""
    return re.sub(r"\{\{FN_FA:.*?\}\}", _repl, text, flags=re.S)


def clean_line_for_persian(line: str) -> str:
    line = strip_fn_fa(line)
    line = strip_balanced_typst_macros(line)
    line = MD_LINK_URL_RE.sub(r"\1", line)
    line = RAW_URL_RE.sub(" ", line)
    line = INLINE_CODE_RE.sub(" ", line)
    line = re.sub(r"</?u>", "", line)
    return line


# ---------------------------------------------------------------------------
# 1. Hard Orthography, Script & Complex-Predicate Integrity Errors
# ---------------------------------------------------------------------------
ERROR_RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("arabic_yeh", re.compile(r"\u064a"), "Use Persian ی (U+06CC) instead of Arabic ي (U+064A)."),
    ("arabic_kaf", re.compile(r"\u0643"), "Use Persian ک (U+06A9) instead of Arabic ك (U+0643)."),
    ("arabic_teh_marbuta", re.compile(r"\u0629"), "Replace Arabic ة (U+0629) with ه or ت."),
    ("presentation_form", re.compile(r"[\ufb50-\ufeff]"), "Replace Arabic presentation form with canonical Unicode."),
    ("comma_ra", re.compile(r"،\s*را(?=$|[\s.،؛!؟»\)\]])"), "Never place a comma immediately before را."),
    ("dash_ra", re.compile(r"—\s*را(?=$|[\s.،؛!؟»\)\]])"), "Never place an em-dash immediately before را."),
    ("comma_dash", re.compile(r"،\s*—|(?<!—)—\s*،"), "Avoid colliding comma and em-dash (، — or — ،)."),
    (
        "spaced_mi",
        re.compile(r"(?:^|[\s«\(\[—])(ن?می|برن?می|درن?می|فران?می|فرون?می|بازن?می)\s+[آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]"),
        "Join verbal prefix می/نمی/برمی with ZWNJ (U+200C) instead of a space.",
    ),
    ("kasreh_zwnj", re.compile(r"\u0650\u200c|\u200c\u0650"), "Do not place ZWNJ adjacent to kasreh (ِ)."),
    ("daemi_zwnj", re.compile(r"دائمی\u200c"), "Remove stray trailing ZWNJ after دائمی."),
    ("double_zwnj", re.compile(r"\u200c\u200c"), "Remove doubled ZWNJ."),
    ("zwnj_space", re.compile(r"\u200c | \u200c"), "Remove space adjacent to ZWNJ."),
    ("inside_guillemet_ezafe", re.compile(r"[ا-ی][\u0650\u0654]»|[ا-ی][\u0650\u0654]›"), "Place ezafe kasreh outside closing guillemet (»ِ), not inside."),
    ("ascii_decimal_in_fa", re.compile(r"[۰-۹]+\.[۰-۹]+"), "Use Persian decimal separator (٫) instead of ASCII dot inside Persian digits."),
    ("ascii_comma_in_fa", re.compile(r"[\u0600-\u06FF\u200c],(?:\s|$)"), "Use Persian comma (،) instead of ASCII comma (,)."),
    ("ascii_semicolon_in_fa", re.compile(r"[\u0600-\u06FF\u200c];(?:\s|$)"), "Use Persian semicolon (؛) instead of ASCII semicolon (;)."),
    ("ascii_qmark_in_fa", re.compile(r"[\u0600-\u06FF\u200c]\?"), "Use Persian question mark (؟) instead of ASCII '?'."),
    ("english_curly_quotes_in_fa", re.compile(r"[“”‘’]"), "Use Persian guillemets «...» (nested ‹...›) instead of English quotes."),
    ("double_excl", re.compile(r"!!"), "Remove doubled exclamation mark (!!)."),
    ("dash_period", re.compile(r"—\."), "Remove invalid em-dash + period collision (—.)."),
    ("verb_ra", re.compile(r"(?<![آا-ی\u200c])(?:بود|شد|کرده(?:‌اند|\u200cاند|\s+است)|است|اند)\s+را(?=$|[\s.،؛!؟»])"), "Ungrammatical finite verb followed directly by را."),
    ("daram_mikham_bug", re.compile(r"دارم\s+می[\u200c\s]?خواهم"), "Double-present verb typo (دارم می‌خواهم)."),
    (
        "broken_complex_predicate_seda",
        re.compile(r"صدای\u0650?\s+(?:من|تو|او|ما|شما|آنها|آن\u200cها|ایشان)\s+را\s+(?:ن?می\u200c)?(?:زن|زد)"),
        "Never split X را صدا زدن with ezafe + را; write «من را صدا نمی‌زند».",
    ),
    (
        "false_colon_indirect_speech",
        re.compile(r"(?:گفت|می\u200cگوید|پرسید|می\u200cپرسد|پاسخ\s+داد|توضیح\s+داد|فکر\s+کرد|فکر\s+می\u200cکند):\s+که(?=\s)"),
        "Never put a direct-speech colon before an indirect «که» clause.",
    ),
    (
        "comma_crying_calque",
        re.compile(r"(?:گریه|هق\u200cهق|زار)\s+(?:می\u200cکند|کرد|می\u200cزند|زد)،"),
        "English comma-spliced crying beat; use «با گریه می‌گوید: ...» or «زار می‌زند: ...».",
    ),
]


# ---------------------------------------------------------------------------
# 2. Universal Anti-Calque, Dubbing-Cliché, ZWNJ & Lexicon Rules
# ---------------------------------------------------------------------------
CALQUE_RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("tavasote", re.compile(r"(?<![آا-ی\u200c])توسط(?:\u0650|\s|$)"), "Convert توسطِ passive to active voice, impersonal 3rd-person plural, or agentless شدن."),
    ("mibashad", re.compile(r"(?<![آا-ی\u200c])می[\s\u200c]?باشد(?![آا-ی\u200c])"), "Replace bureaucratic می‌باشد with است."),
    ("va_ya", re.compile(r"(?<!\S)و یا(?!\S)"), "Replace bureaucratic و یا with یا."),
    ("morede_gharar", re.compile(r"مورد\u0650?\s+\S+\s+قرار"), "Replace موردِ...قرار گرفتن with an active Persian verb."),
    ("be_daste_passive", re.compile(r"به دست\u0650?\s+\S+\s+(?:شد|شدند|می\u200cشد|گردید)"), "Convert passive به دستِ X شد to an active verb."),
    ("surat_gereft", re.compile(r"صورت\s+(?:گرفت|می\u200cگرفت|گرفته|نگرفت|نگرفته|می\u200cگیرد|خواهد\s+گرفت|پذیرفت|می\u200cپذیرد|بگیرد)"), "Replace صورت گرفت with a concrete Persian verb."),
    (
        "anjam_all",
        re.compile(
            r"(?<![آا-ی\u200c])انجام(?:ش|تان|شان)?\s+(?:داد|دادم|دادی|دادیم|دادید|دادند|داده|نداده|نداد|"
            r"می\u200cدهد|می\u200cدهم|می\u200cدهی|می\u200cدهیم|می\u200cدهید|می\u200cدهند|می\u200cداد|می\u200cدادم|می\u200cدادند|"
            r"دهد|دهند|بدهد|بدهم|بدهی|بدهیم|بدهید|بدهند|شد|شدند|شده|می\u200cشد|می\u200cشود|بشود|"
            r"گرفت|گرفتند|گرفته|می\u200cگیرد|می\u200cگرفت|بگیرد)(?=$|[\s.،؛:!؟«»])"
        ),
        "Replace weak light verb انجام دادن/شدن/گرفتن with a concrete Persian verb.",
    ),
    ("tahte_tasir_calque", re.compile(r"تحت\u0650?\s+تأثیر\s+قرار"), "Replace تحتِ تأثیر قرار گرفتن with a living verb (به دلش نشست / اثر گذاشت)."),
    ("tajrobeh_calque", re.compile(r"تجربه\s+(?:کرد|کردند|کرده|می\u200cکند|می\u200cکنند|می\u200cکرد)"), "Replace calqued تجربه کردن with چشید / از سر گذراند / دچار شد."),
    ("shahed_bud", re.compile(r"شاهد\u0650?\s+\S+.*?\s+(?:بود|است|هستند|بودند)"), "Replace inanimate temporal subject شاهدِ ... بود with a temporal adverbial."),
    ("be_onvane", re.compile(r"به[\s\u200c]?عنوان\u0650?(?=\s)"), "Replace به‌عنوانِ with در کسوتِ / در مقامِ / همچون / bare predicate."),
    ("role_yek_calque", re.compile(r"(?:در\s+مقام\u0650?|به\s+مثابهٔ|در\s+قامت\u0650?)\s+یک(?=\s)"), "Drop indefinite یک in Persian role constructions."),
    ("be_towre", re.compile(r"به[\s\u200c]?طور(?:\u0650|\s)"), "Replace به‌طورِ + adjective with a natural Persian adverb."),
    ("be_tarze", re.compile(r"به[\s\u200c]?طرز(?:\u0650|ی|\s)"), "Replace به‌طرزِ / به‌طرزی + adjective with a natural Persian adverb."),
    ("be_surate", re.compile(r"به[\s\u200c]?صورت(?:\u0650|\s)"), "Replace به‌صورتِ + adjective with a natural Persian adverb."),
    ("be_shekl_adverbial", re.compile(r"به\s+شکل\u0650?\s+(?:عجیبی|غریبی|دلپذیری|غیرمنتظره\u200cای|ناگهانی|خاصی)|به\s+شکلی\s+[آا-ی]"), "Replace adverbial به شکلِ / به شکلی + adj with an organic Persian adverb."),
    ("be_alamat_dubbing", re.compile(r"به\s+علامت\u0650?\s+"), "Replace dubbing cliché به علامتِ with natural gesture phrasing."),
    ("mabni_bar", re.compile(r"مبنی\s+بر(?=\s)"), "Replace bureaucratic مبنی بر with natural clause linkage."),
    ("az_tariqe", re.compile(r"از\s+طریق(?:\u0650|\s)"), "Replace از طریقِ with با / از راهِ / از رهگذرِ."),
    ("be_vasileye", re.compile(r"به[\s\u200c]?وسیلهٔ?(?=\s)"), "Replace به وسیلهٔ with با / به دستِ."),
    ("dar_morede", re.compile(r"در\s+مورد(?:\u0650|\s)"), "Prefer دربارهٔ / برایِ over bureaucratic در موردِ."),
    ("dar_rastaye", re.compile(r"در\s+راستای(?:\u0650|\s)"), "Replace bureaucratic در راستایِ with برایِ / در خدمتِ / در جهتِ."),
    ("dar_rabete_ba", re.compile(r"در\s+رابطه\s+با"), "Replace در رابطه با with دربارهٔ."),
    ("dar_khosus", re.compile(r"در\s+خصوص\u0650?(?=\s)"), "Replace bureaucratic در خصوصِ with دربارهٔ."),
    ("be_manzure", re.compile(r"به\s+منظور\u0650?(?=\s)"), "Replace bureaucratic به منظورِ with برایِ."),
    ("ali_raghm", re.compile(r"علی[\s\u200c]?رغم\u0650?(?=\s)"), "Prefer با وجودِ / با اینکه over علی‌رغم."),
    ("bare_alayhe", re.compile(r"(?<![آا-ی\u200c])بر\s+علیه\u0650?(?![آا-ی\u200c])"), "Replace ungrammatical بر علیه with علیه or بر ضدِّ."),
    ("ifa_naqsh", re.compile(r"ایفا(?:ی\u0650?)?\s+نقش|نقش(?:ی)?\s+.*?ایفا"), "Replace نقش ایفا کردن with نقش داشتن."),
    ("barkhordar", re.compile(r"برخوردار"), "Replace calqued برخوردار بود with داشت / بهره‌مند بود."),
    ("daraye", re.compile(r"(?<![آا-ی\u200c])دارای\u0650?(?=\s)"), "Replace bureaucratic adjectival دارایِ with با or direct Ezafe."),
    ("kelid_khord", re.compile(r"کلید\s+خورد"), "Replace newsroom cliché کلید خورد with آغاز شد / به راه افتاد."),
    ("jaraghe_khord", re.compile(r"جرقه\s+خورد"), "Replace newsroom cliché جرقه خورد with آغاز شد / درگرفت."),
    ("androgynous_hormone_trap", re.compile(r"آندروژن\s+(?:بود|است|و\s+زیبا)"), "Use آندروژین (androgynous), not آندروژن (male hormone)."),
    ("ragham_zad", re.compile(r"رقم\s+(?:زد|می\u200cزند|زده|بزند)"), "Replace newsroom cliché رقم زد with a concrete action verb."),
    ("chalesh", re.compile(r"چالش"), "Replace NGO/newsroom buzzword چالش in literary/historical prose."),
    ("senario", re.compile(r"سناریو"), "Replace corporate buzzword سناریو with طرح / پیشامد / دورنما."),
    ("ruykerd", re.compile(r"رویکرد"), "Replace bureaucratic رویکرد with مشی / شیوهٔ برخورد / سیاست."),
    ("farayand", re.compile(r"فرایند|فرآیند"), "Replace bureaucratic فرایند with کار / مراحل / رویه."),
    ("nemud_gardid", re.compile(r"(?<![آا-ی\u200c])(?:می\u200c)?(?:نمود|گردید)(?:ند|م|ی|یم|ید)?(?=$|[\s.،؛:!؟«»])"), "Replace archaic نمود/گردید with کرد/شد."),
    ("namayad", re.compile(r"(?<![آا-ی\u200c])(?:می\u200c)?نمای(?:د|ند|م|ی|یم|ید)(?=$|[\s.،؛:!؟«»])"), "Replace archaic نماید/می‌نماید with کند/می‌کند."),
    ("gardad", re.compile(r"(?<![آا-ی\u200c])گرد(?:د|ند)(?=$|[\s.،؛:!؟«»])"), "Replace archaic گردد with شود."),
    ("in_vaqeiat_calque", re.compile(r"این\s+واقعیت\s+که"), "Replace calque این واقعیت که with a direct clause."),
    ("sabab_shod_ta", re.compile(r"(?:سبب|باعث)\s+شد\s+تا"), "Drop redundant تا after باعث/سبب شد, or use a direct causative verb."),
    ("dar_hale_hazer", re.compile(r"در\s+حال\u0650?\s+حاضر"), "Prefer اکنون / حالا / امروزه over bureaucratic در حالِ حاضر."),
    ("dar_sathe_calque", re.compile(r"در\s+سطح\u0650?\s+(?:کشور|جهانی|بین\u200cالمللی)"), "Replace در سطحِ کشور/جهانی with در سراسرِ کشور / در عرصهٔ جهانی."),
    ("qabele_calque", re.compile(r"قابل\u0650?\s+(?:درک|فهم|تصور|پیشگیری|استفاده|پیش\u200cبینی|قبول|توجه)"), "Replace calqued قابلِ X with natural Persian (-نی / -پذیر / verb)."),
    ("dayeratolmaarefi_calque", re.compile(r"دایر[ةه]\u200c?المعارفی(?:\u200c?تر|ترین)?"), "Replace دایرةالمعارفی with دانشنامه‌ای / جامع."),
    ("numeric_hundred_calque", re.compile(r"(?:یازده|دوازده|سیزده|چهارده|پانزده|شانزده|هفده|هجده|نوزده)[\s\u200c]?صد(?![آا-ی])"), "Replace English twelve-hundred calque with هزار و دویست etc."),
    ("mowj_mizad", re.compile(r"موج\s+می\u200cزد|در\s+(?:فضا|هوا)\s+موج\s+می\u200c(?:زد|زند|بزند)"), "Replace cliché موج می‌زد with a concrete verb."),
    ("az_anjayi_ke", re.compile(r"از\s+آنجایی\s+که"), "Replace stiff از آنجایی که with چون / از آنجا که."),
    ("be_dalil_inke", re.compile(r"به\s+دلیل\u0650?\s+اینکه"), "Replace heavy به دلیلِ اینکه with چون / از بس."),
    ("sar_baz_zad_az_tail", re.compile(r"سر\s+باز\s+(?:زد|می\u200cزد|می\u200cزند|زدند|زده)\s+از"), "Move از-complement before سر باز زد (SOV)."),
    ("emtena_az_tail", re.compile(r"امتناع\s+(?:کرد|می\u200cکرد|می\u200cکند|کردند|ورزید)\s+از"), "Move از-complement before امتناع کرد (SOV)."),
    ("shoroo_be_gerund", re.compile(r"شروع\s+(?:کرد|کردم|کرده|کرده\u200cام|کردند|می\u200cکند|می\u200cکنم|می\u200cکنند|می\u200cکرد|کنی)\s+به\s+[آا-ی\u200c]+ن\u0650?\s"), "Replace English gerund calque (شروع کرد به ...نِ) with finite subjunctive."),
    ("idea_calque", re.compile(r"(?<![آا-ی\u200c])ایده\u200cای\s+(?:ندارد|ندارم|نداشت|نداشتم|ندارند)"), "Replace English 'has no idea' calque with اصلاً نمی‌داند / روحش هم خبر ندارد."),
    ("sex_kardan_calque", re.compile(r"(?<![آا-ی\u200c])سکس\s+(?:کرد|کردم|کردی|کردند|می\u200cکند|می\u200cکنم|می\u200cکنند|می\u200cکرد|کنم|کند|کنند|کرده)"), "Use سکس داشتن (never سکس کردن)."),
    ("buye_shenidan_calque", re.compile(r"بوی\u0650?\s+[^.،؛؟!\n]{1,30}\s+را\s+(?:شنید|می\u200cشنو)"), "Use بویِ X را حس کردن / به مشام رسیدن (never شنیدن)."),
    ("clitic_negaran_montazer", re.compile(r"(?<![آا-ی\u200c])(?:نگران|منتظر)(?:م|ت|ش|مان|تان|شان)\s+(?:است|بود|هستند|بودند)"), "Write نگرانِ من است / منتظرِ من است (never clitic نگرانم است)."),
    ("chashm_forubast", re.compile(r"چشم\s+(?:به|از)\s+جهان\s+(?:گشود|فرو?بست|فرو?بندد|فرومی\u200cبندد)|دیده\s+(?:به|از)\s+جهان"), "Replace worn ensha cliché چشم به جهان گشود/فروبست."),
    ("rakht_cliche", re.compile(r"رخت[ِ\s]+(?:سفر|اقامت)\s+(?:بست|بربست|افکند)|رخت\s+بربست"), "Replace worn dubbing/ensha cliché رختِ سفر بست."),
    ("azm_jazm", re.compile(r"عزم[ِ\s]+(?:خود|خویش|شان|ش)\s+را\s+جزم"), "Replace worn cliché عزم را جزم کرد."),
    ("bakht_yar", re.compile(r"بخت\s+(?:با\s+\S+\s+)?یار\s+(?:بود|نبود|شد|نشد|است|نیست)"), "Replace worn cliché بخت یار بود."),
    ("notfeh", re.compile(r"نطفهٔ\s+\S+"), "Check dubbing cliché نطفهٔ X بسته شد."),
    ("dubbing_register_slip", re.compile(r"اماکن\u0650?\s+عمومی|بانگ\s+زد|عنان\s+از\s+کف"), "Replace stiff dubbing phrasing."),
    ("alijenab_khakestari", re.compile(r"عالی[\u200c\s]?جناب[ِ\s]+خاکستری"), "Render éminence grise as متنفذِ پشتِ پرده."),
    ("elektrikitar_calque", re.compile(r"الکتریکی\u200c?تر"), "Replace literal metaphor الکتریکی‌تر with پرشراره‌تر / پُرشورتر."),
    ("qodrate_meghnatisi_calque", re.compile(r"قدرت\u0650?\s+مغناطیسی"), "Replace literal metaphor قدرتِ مغناطیسی with کشش و جاذبهٔ مسحورکننده."),
    ("dar_puste_khod_calque", re.compile(r"در\s+پوست\u0650?\s+خود(?:م|ش|شان)?\s+جا"), "Replace literal 'get into my own skin' with در کالبدِ خویش آرام گرفتن / در تنِ خودم آرام گرفتن."),
    ("savage_hordes_calque", re.compile(r"اردوهای\u0650?\s+وحشی"), "Use جوقه‌هایِ وحشی for 'savage hordes' (اردو means camp/army)."),
    ("concentration_camp_calque", re.compile(r"اردوگاه\u200cهای\u0650?\s+تجمیعی"), "Use standard Persian اردوگاه‌هایِ کارِ اجباری for concentration camps."),
    ("fe_ye_bozorg_calque", re.compile(r"با\s+ف\u0650?ی\u0650?\s+بزرگ"), "Never calque 'with a capital C' as با فِیِ بزرگ; render idiomatically."),
    ("dar_sathe_shakhsi", re.compile(r"در\s+سطح\u0650?\s+شخصی"), "Replace English calque در سطحِ شخصی ('on a personal level') with در زندگیِ شخصی / شخصاً."),
    ("dar_vaqeiat_calque", re.compile(r"(?:^|[\s«(])در\s+واقعیت،"), "Replace literal 'In reality,' calque در واقعیت، with در عمل، / در اصل،."),
    ("az_pish_tadarok", re.compile(r"از\u200c?پیش\u200c?تدارک\u200c?دیده\u200c?شده"), "Replace bloated compound ازپیش‌تدارک‌دیده‌شده with آماده / از پیش آماده."),
    ("sayer_ezafe", re.compile(r"سایر\u0650\s"), "سایر does not take ezafe (سایرِ -> سایر)."),
    ("heyjdah", re.compile(r"هیجده"), "Spell هجده (not هیجده)."),
    ("talombar_typo", re.compile(r"تلمبار"), "Spell تلنبار (not تلمبار)."),
    ("bekolli_glue", re.compile(r"(?<![آا-ی\u200c])بکلی(?![آا-ی\u200c])"), "Spell به‌کلّی (not بکلی)."),
    ("sar_o_kalleh_ezafe", re.compile(r"سرِوکله"), "Spell سر و کله / سروکله without ezafe before و."),
    ("malae_aam", re.compile(r"ملاء\u0650?\s+عام|(?<![آا-ی\u200c])ملاعام(?![آا-ی\u200c])"), "Spell ملأ عام."),
    ("be_dam_zwnj", re.compile(r"به\u200cدام"), "Write به دام (spaced prepositional phrase)."),
    ("del_ezafe_man", re.compile(r"دلِمان"), "Write دلمان without ezafe."),
    ("an_suye_bad", re.compile(r"آنِ\s+سویِ"), "Write آن سویِ (no ezafe on آن)."),
    ("jadeh_hamvar", re.compile(r"جاده\s+را\s+.*?هموار"), "Replace calque جاده را هموار کرد with زمینه را فراهم کرد."),
    ("bikifarmande_typo", re.compile(r"بی[\s\u200c]?کیفرمانده"), "Write بی‌کیفر مانده."),
    ("sadeloh_glue", re.compile(r"سادهلوح|یکدلنه"), "Fix glued/missing-letter typo (ساده‌لوح / یکدلانه)."),
    ("bejamandeh_glue", re.compile(r"(?<![آا-ی\u200c])بهجا[آا-ی]*"), "Insert ZWNJ in به‌جا / به‌جامانده."),
    ("asab_kherdkon", re.compile(r"اعصاب[\s\u200c]?خردکن"), "Avoid colloquial اعصاب‌خردکن in serious literary prose."),
    ("inshalla_slang", re.compile(r"ایشالا"), "Avoid colloquial ایشالا outside phonetic dialogue."),
    ("halvahalva_slang", re.compile(r"حلواحلوا"), "Avoid slang حلواحلوا in serious literary prose."),
    ("zereshk_slang", re.compile(r"زرشک!"), "Avoid slang زرشک! in serious literary prose."),
    ("bad_kgb", re.compile(r"کی[\s\u200c]?جی[\s\u200c]?بی|ک[\s\u200c][گج][\s\u200c]ب"), "Use standard Iranian کاگ‌ب."),
    ("bad_gru", re.compile(r"گ[\s\u200c]ر[\s\u200c]و(?![آا-ی])"), "Use standard Iranian گِ‌رِ‌او."),
    ("bad_bmw", re.compile(r"(?<![آا-ی\u200c])بی[\s\u200c]ام[\s\u200c]و"), "Use standard Iranian ب‌ام‌و."),
    ("bad_ddt", re.compile(r"دِ\.دِ\.تِ"), "Use standard Iranian ددت."),
    ("bad_pcb", re.compile(r"پ\.س\."), "Move unfamiliar foreign party acronyms to {{FN_FA:...}}."),
    (
        "zwnj_compound_adverb",
        re.compile(
            r"(?<![آا-ی\u200c])(?:همه\s+چیز|هیچ\s+چیز|همه\s+جا|هیچ\s+جا|هیچ\s+کس|هیچ\s+گاه|هیچ\s+وقت|"
            r"به\s+شدّ?ت|بی\s+آنکه|به\s+سادگی|به\s+ندرت|به\s+روشنی|به\s+تازگی|به\s+سرعت|به\s+درستی|"
            r"به\s+خوبی|به\s+راحتی|به\s+تدریج|به\s+آسانی|به\s+زودی|به\s+ویژه|به\s+آرامی|به\s+غایت|"
            r"به\s+نحوی|به\s+گونه\u200cای|یک\s+باره|این\s+گونه|آن\s+گونه|این\s+چنین|"
            r"این\s+جا|آن\s+جا|زنده\s+زنده)(?![آا-ی\u200c])"
        ),
        "Use locked ZWNJ/closed form (همه‌چیز، اینجا، بی‌آنکه، به‌شدّت، به‌زودی، ...).",
    ),
    ("spaced_preverb_misc", re.compile(r"در\s+می\u200cآور|بر\s+بیای|همراه\u200cشان"), "Fix preverb spacing (درمی‌آور / بربیای / همراهشان)."),
    (
        "pop_culture_overtranslation",
        re.compile(r"گارد\u0650?\s+ساحلی\s+روی\u0650?\s+ماهواره|بازی\u0650?\s+مار\s+(?:کند|کنم|کنید|می\u200cکند|کرد)|فصل\u0650?\s+پاسیو"),
        "Over-translated iconic Western pop-culture title/game or Tehran false friend (Baywatch -> بِی‌واچ, Nokia Snake -> اسنیک بازی کند, patio-season -> فصلِ کافه‌تراس).",
    ),
    (
        "baraye_infinitive_ast_calque",
        re.compile(r"برای\u0650?\s+(?:مسخره|اذیت|تحقیر|توهین|سرزنش|تهدید)\s+کردن\s+(?:است|بود)"),
        "Opaque English 'is meant to [verb]' calque (e.g. لقبش برایِ مسخره کردن است); rewrite with explicit subject/object (با این لقب مسخره‌اش می‌کنند).",
    ),
    (
        "nonword_delzan_tachtach",
        re.compile(r"(?<![آا-ی\u200c])(?:تچ\u200cتچ|دل\u200cزن(?![آا-ی]))"),
        "Non-idiomatic Persian coinage (تچ‌تچ -> با زبانش تَق صدا درآورد / نوچ‌نوچ; دل‌زن -> دل‌زننده).",
    ),
    (
        "western_essay_speak_calque",
        re.compile(r"«(?:به\u200c?مقتضای\u0650?|به\u200c?موجب\u0650?|به\u200c?هرروی\u0650?|علی\u200c?الظاهر)»ها|بالاروی\u0650?\s+اجتماعی|سایه\u200cبه\u200cسایهٔ\s+یک\s+دکتر"),
        "Over-translated Western essay-speak or English buzzword/idiom (transliterate «دِرفور»ها / سوشال کلایمر, or use native کارآموزی کنارِ دستِ یک دکتر).",
    ),
    (
        "homograph_poresh_mikonand",
        re.compile(r"(?<![آا-ی\u200c])پرش\s+می\u200c(?:کن|کرد)"),
        "Unvoweled homograph «پرش می‌کنند» misreads as «پَرِش» (jumping); add damma («پُرش می‌کنند»).",
    ),
]


# ---------------------------------------------------------------------------
# 3. Syntactic & Structural AI-Slop Warnings (English SVO -> Persian SOV Leaks)
# ---------------------------------------------------------------------------
SYNTAX_AND_SLOP_WARNINGS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "post_posed_dialogue_tag",
        re.compile(r"(?<!کادر)،\s*(?:گفت|می\u200cگوید|پرسید|می\u200cپرسد|جیغ\s+زد|جیغ\s+می\u200cزند|داد\s+زد|پاسخ\s+داد|زمزمه\s+کرد|لب\s+می\u200cزند)(?:\.|!|؟|\s|$)"),
        "English post-posed dialogue tag; pre-pose reporting verb + colon (گفت: ...).",
    ),
    (
        "post_posed_thought_tag",
        re.compile(r"،\s*(?:فکر\s+کرد|فکر\s+می\u200cکنم|فکر\s+می\u200cکند|اندیشید|می\u200cشنود|شنید)(?:\.|!|؟|\s|$)"),
        "English post-posed thought/perception tag; pre-pose (با خودش فکر کرد: ...).",
    ),
    (
        "post_verbal_tail",
        re.compile(r"(?<![آا-ی\u200c])(?:است|بود|بودند|شد|شدند|می\u200cشود|می\u200cکند|می\u200cکنند)\s+(?:برای\u0650?\s+|رو\s+به\s+)"),
        "Possible post-verbal English tail after finite verb; move purpose/complement before verb (SOV).",
    ),
    (
        "post_verbal_be_inf",
        re.compile(r"(?:می\u200cگذران(?:م|ی|د|یم|ید|ند)|گذراند(?:م|ی|یم|ید|ند)?)\s+به\s+[آا-ی\u200c]+ن\u0650?"),
        "English 'spend time doing' post-verbal tail; place به + infinitive before the verb (SOV).",
    ),
    (
        "post_verbal_baraye_inke",
        re.compile(r"(?:می\u200c[آا-ی]+(?:م|ی|د|یم|ید|ند)|نبود|نیست|ماند|خرید|آوردند)\s+(?:فقط\s+)?برای\u0650?\s+(?:اینکه|این\u200cکه|آنکه|آن\u200cکه)"),
        "Possible post-verbal برایِ اینکه tail; check if SOV placement or تا-clause flows more naturally.",
    ),
    (
        "post_verbal_ba_farq",
        re.compile(r"(?:فرق\s+کرده\s+بود|فاصله\s+داشت|فرق\s+داشت|مقایسه\u200c(?:اش|شان)?\s+(?:کنم|کند|می\u200cکند|کرد))\s+با\s+"),
        "Post-verbal comparison tail (... با X); move با X before the finite verb (SOV).",
    ),
    (
        "post_verbal_be_complement",
        re.compile(r"(?:اشاره\s+(?:می\u200cکند|کرد|کرده\s+بود|می\u200cکرد)|تبدیل\s+(?:می\u200cشود|شد|شده\s+بود|می\u200cشد)|(?:خیره|زل)\s+(?:می\u200cشود|شد|می\u200cزند|زد|شده\s+بود)|نگاه\s+(?:می\u200cکند|کرد|می\u200cکرد))\s+به\s+"),
        "Post-verbal به complement (اشاره کرد به / تبدیل شد به / زل زد به); place به + complement before the verb (SOV).",
    ),
    (
        "post_verbal_hangami_tail",
        re.compile(r"(?<![آا-ی\u200c])(?:است|بود|شد|کرد|رفت|آمد|می\u200cکند|می\u200cشود)\s+(?:هنگامی\s+که|وقتی\s+که)\s+"),
        "Trailing temporal clause after finished finite verb; consider front-loading وقتی/هنگامی که (SOV).",
    ),
    (
        "orphaned_ra_coord",
        re.compile(r"(?<![آا-ی\u200c])(?:این|آن)\s+را\s+[^.؟!\n]{4,45}(?:زل\s+می\u200cزن|نگاه\s+می\u200cکن|می\u200cنشین|می\u200cایست|می\u200cخند|می\u200cرود|می\u200cآید)[آا-ی]*\s+و\s+"),
        "Orphaned object+را before an unrelated intransitive verb; move object+را next to its governing transitive verb.",
    ),
    (
        "stranded_double_ke",
        re.compile(r"،\s*که\s+(?:(?!،\s*(?:اما|ولی)\b)[^.؟!؛\n]){5,90}\s+که\s+"),
        "Nested double-«که» inside an unclosed non-restrictive clause; verify the first subject closes its own verb cleanly.",
    ),
    (
        "inanimate_plural_verb",
        re.compile(
            r"(?<!برای\u0650\s)(?<!این\s)(?:برگ\u200cها|سال\u200cها|روزها|ماه\u200cها|هفته\u200cها|کتاب\u200cها|واژه\u200cها|جمله\u200cها|ساختمان\u200cها|خیابان\u200cها|اتفاق\u200cها|کارها|چیزها)(?!\s+را\b)\s+(?:[^\n.،؛؟!]{0,35}\s+)?(?!(?:ن?می\u200c)?(?:تواند|ماند|خواند|داند|راند|نشاند|گذراند|برگرداند|رساند|کشاند)\b)[آا-ی\u200c]{2,}(?:ند|اند|بودند|شدند|کردند|می\u200cکنند|می\u200cشوند|می\u200cرسند|گذشتند|ریختند)(?=$|[\s.،؛؟!])"
        ),
        "Standard Persian uses singular verbs with inanimate plural subjects (برگ‌ها ریخت، سال‌ها گذشت).",
    ),
    (
        "predicate_yek_calque",
        re.compile(r"(?<![آا-ی\u200c])یک\s+(?:معلم|پزشک|نویسنده|مورخ|وکیل|استاد|دانشجو|ابزار|روش|نشانه|مسئله)\s+(?:است|بود|می\u200cشود)(?=$|[\s.،؛؟!])"),
        "English 'a/an' predicate calque; Persian predicate nouns are usually bare (معلم است).",
    ),
    (
        "semicolon_neg_pivot",
        re.compile(r"(?<![آا-ی\u200c])(?:نیست(?:ند)?|نبود(?:ند)?|ندار(?:د|ند|یم|ید)|نمی\u200c[آا-ی\u200c]+)؛(?!\s*(?:چون|زیرا|اما|ولی|تا|اگر|هرچند|با\s+اینکه|بنابراین|پس|از\s+این\s+رو|در\s+نتیجه|شاید|البته))"),
        "Possible AI-slop semicolon negative parallelism (X نیست؛ Y است). State Y directly unless contrast is source-mandated.",
    ),
    (
        "ai_cliche_fa",
        re.compile(r"(?:هالهٔ\s+ابهام|میدان\u0650?\s+کشمکش|بایگانی\u0650?\s+زنده|پرده\s+برمی\u200cدارد|لایه\u200cهای\u0650?\s+پنهان|به\s+بیان\u0650?\s+دیگر|این\s+نشان\s+می\u200cدهد\s+که|در\s+واقع،|در\s+حقیقت،)"),
        "Common AI-slop phrase or filler transition; tighten or use plain concrete Persian.",
    ),
    (
        "stiff_formal_connector",
        re.compile(r"(?<![آا-ی\u200c])(?:به\u200cگونه\u200cای\s+که|بدین\s+ترتیب)(?![آا-ی\u200c])"),
        "Stiff formal connector; in living literary Persian prefer طوری که / این‌طوری.",
    ),
    (
        "an_do_start",
        re.compile(r"(?:^|(?<=\.\s)|(?<=\n))آن\s+دو(?!\s+(?:تا|تایِ|تای|نفر|خواهر|برادر|پسر|دختر|زن|مرد|کتاب|روز|سال|ماه|هفته|شب|ساعت|بار|نکته|مورد|دسته|گروه))(?![آا-ی\u200c])"),
        "Sentence-initial «آن دو» dubbing/calque opener; check if pro-drop or names read more naturally.",
    ),
    (
        "english_comma_after_va",
        re.compile(r"(?:^|[\s—«(])و،\s+[^،.؛\n]{2,45}،"),
        "English-skeleton comma-wedged parenthetical right after «و» (و، ...،); integrate smoothly into Persian rhythm.",
    ),
    (
        "balatar_az_hame_calque",
        re.compile(r"بالاتر\s+از\s+همه"),
        "Literal calque of English 'above all' (بالاتر از همه); prefer پیش از هر چیز / بیش از همه / به‌ویژه.",
    ),
    (
        "comma_wedged_adverb",
        re.compile(r"،\s*(?:به‌ویژه|به\s+ویژه|طبعاً|البته|دست‌کم|به‌ناگزیر|بی‌پرده\s+بگویم|پیداست)،"),
        "English-skeleton adverb stranded between commas (، به‌ویژه،); drop commas or front-load naturally.",
    ),
    (
        "bureaucratic_gharar_compound",
        re.compile(r"(?:در\s+(?:تضاد|تعارض|تقابل|برابرش|محاصرهٔ|زیرِ\s+سایهٔ)\s+|(?:آماجِ|هدفِ)\s+\S+\s+|مدِّ\s*نظر\s+)قرار\s+(?:(?:می\u200c?)?(?:گیر|گرفت|دار|داشت|داد|ده))"),
        "Bloated bureaucratic «قرار گرفتن/دادن» compound verb; replace with a direct Persian verb (در تعارض بود، افتاد، حمله شد، ...).",
    ),
    (
        "hamchon_rooz_roshan",
        re.compile(r"همچون\s+روز\u0650?\s+روشن"),
        "Stiff «همچون روزِ روشن» calque; use living Persian «مثلِ روز روشن» or «چون روز روشن».",
    ),
    (
        "who_what_copula_calque",
        re.compile(r"(?:^|[\s،—«(])(?:به\s+خاطر\u0650?|از|به)\s+(?:چیزی|کسی)\s+که\s+(?:هست|هستی|هستم|بود|بودی|بودم|شده\u200cاند|شده\u200cای)(?=$|[\s.،؛!؟»])"),
        "English 'who/what [pronoun] is/was' calque (e.g. به چیزی که هست افتخار کند / از کسی که بودم); reframe idiomatically (به خودش / از خودِ قبلی‌ام).",
    ),
    (
        "existential_worse_split",
        re.compile(r"(?:چیزای\u0650?|چیزهای\u0650?|چیزهایی)\s+(?:بدتری|بهتری|مهم\u200cتری)\s+از\s+[^.؟!\n]{8,90}\s+هست\s+که"),
        "Split English existential-comparative calque (چیزایِ بدتری از [...] هست که...); reframe naturally in Persian (غصه‌هایِ بدتر از ... هم هست / آدم باید نگرانِ ... باشد).",
    ),
    (
        "purposive_raised_to_calque",
        re.compile(r"(?:بزرگش|بزرگم|بزرگت|تربیتش|تربیتم|تربیتت)\s+(?:کرده\s+بود|کرده\u200cاند|کرده|کرد|کردند)\s+که\s+"),
        "English 'raised/trained someone to [V]' purposive calque missing طوری/جوری (e.g. طوری بارش آورده بود که...).",
    ),
]


DIALOGUE_SPLIT_RE = re.compile(
    r"(?:گفت|می\u200cگوید|پرسید|می\u200cپرسد|داد\s+زد|داد\s+می\u200cزند|فریاد\s+زد|زمزمه\s+کرد|نجوا\s+کرد|جواب\s+داد|پاسخ\s+داد):\s*([^.!؟\n]+)"
)
GUILLEMET_SPAN_RE = re.compile(r"«([^»]+)»")
NARRATION_COLLOQUIAL_LEAK_RE = re.compile(
    r"(?<![آا-ی\u200c])(?:ایناهاش|جلوم|جلوش|گوشیش|داغون|چی\s+هست)(?![آا-ی\u200c])"
)
DIALOGUE_COLLOQUIAL_MARK_RE = re.compile(
    r"(?<![آا-ی\u200c])(?:می\u200cشه|نمی\u200cشه|اونجا|برات|بهم|می\u200cخوام|نمی\u200cخوام|سالمه|اگه|یه|اونو|اینو|چجوری)(?![آا-ی\u200c])"
)
DIALOGUE_KETABI_MARK_RE = re.compile(
    r"(?<![آا-ی\u200c])(?:نخواهی|نخواهد|آن\u200cقدر|می\u200cخواهم|می\u200cتوانم|نمی\u200cتوانم|زیرا|بسیار)(?![آا-ی\u200c])"
)


def check_register_boundaries(cleaned: str) -> List[Tuple[str, str, str]]:
    """Detect colloquial leaks in pure narration and mixed colloquial+ketabi clashes in one spoken utterance."""
    warns: List[Tuple[str, str, str]] = []
    # 1. Mixed register clash inside a single spoken span
    spoken_spans: List[str] = [m.group(1) for m in DIALOGUE_SPLIT_RE.finditer(cleaned)]
    spoken_spans.extend(m.group(1) for m in GUILLEMET_SPAN_RE.finditer(cleaned))
    for span in spoken_spans:
        m_col = DIALOGUE_COLLOQUIAL_MARK_RE.search(span)
        m_ket = DIALOGUE_KETABI_MARK_RE.search(span)
        if m_col and m_ket:
            warns.append((
                "dialogue_register_clash",
                span[:80].strip(),
                f"Mixed spoken ({m_col.group(0)}) and stiff ketabi ({m_ket.group(0)}) in the same dialogue span.",
            ))

    # 2. Obvious spoken contractions leaking into pure narration (outside dialogue/quotes)
    narration_only = DIALOGUE_SPLIT_RE.sub(" ", cleaned)
    narration_only = GUILLEMET_SPAN_RE.sub(" ", narration_only)
    for m in NARRATION_COLLOQUIAL_LEAK_RE.finditer(narration_only):
        ctx = narration_only[max(0, m.start() - 18) : min(len(narration_only), m.end() + 18)].replace("\n", " ").strip()
        warns.append((
            "narration_colloquial_leak",
            ctx,
            f"Spoken contraction «{m.group(0)}» leaked into literary narration.",
        ))
    return warns


def scan_block_rules(
    text: str,
    include_errors: bool = True,
    include_calques: bool = True,
    include_syntax: bool = True,
) -> Tuple[List[Tuple[str, str, str]], List[Tuple[str, str, str]]]:
    """Reusable API for BMP chapter auditor: returns (hard_hits, syntax_warnings).

    Each item is (rule_label, context_snippet, message).
    """
    cleaned = clean_line_for_persian(text)
    hard_hits: List[Tuple[str, str, str]] = []
    syntax_warns: List[Tuple[str, str, str]] = []

    if include_errors:
        for rule, pat, msg in ERROR_RULES:
            for m in pat.finditer(cleaned):
                ctx = cleaned[max(0, m.start() - 18) : min(len(cleaned), m.end() + 18)].replace("\n", " ").strip()
                hard_hits.append((rule, ctx, msg))
    if include_calques:
        for rule, pat, msg in CALQUE_RULES:
            for m in pat.finditer(cleaned):
                ctx = cleaned[max(0, m.start() - 18) : min(len(cleaned), m.end() + 18)].replace("\n", " ").strip()
                hard_hits.append((rule, ctx, msg))
    if include_syntax:
        for rule, pat, msg in SYNTAX_AND_SLOP_WARNINGS:
            for m in pat.finditer(cleaned):
                ctx = cleaned[max(0, m.start() - 18) : min(len(cleaned), m.end() + 18)].replace("\n", " ").strip()
                syntax_warns.append((rule, ctx, msg))
        syntax_warns.extend(check_register_boundaries(cleaned))

    return hard_hits, syntax_warns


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


def is_persian_prose_line(line: str) -> bool:
    if BLOCK_ID_LINE_RE.match(line):
        return False
    stripped = line.strip()
    if stripped.startswith(("---", "<!--", "//", "#let ", "#import ", "#set ", "#show ")):
        return False
    return len(PERSIAN_CHAR_RE.findall(line)) >= 3


def check_foreign_scripts(line: str, line_no: int) -> list[Finding]:
    findings: list[Finding] = []
    for ch in line:
        if ch.isspace() or ord(ch) < 128:
            continue
        if "\u0600" <= ch <= "\u06FF" or ch in (
            "\u200c", "\u200d", "\u200e", "\u200f", "\u2060",
            "«", "»", "‹", "›", "—", "–", "…", "٫", "٬", "٪", "،", "؛", "؟",
            "•", "°", "×", "→", "←", "↓", "↑", "✓", "✗",
        ):
            continue
        name = unicodedata.name(ch, "")
        if any(tag in name for tag in ("TAMIL", "DEVANAGARI", "CYRILLIC", "CJK", "HIRAGANA", "KATAKANA", "HANGUL", "BENGALI", "THAI")):
            findings.append(
                Finding("ERROR", "foreign_script_leak", line_no, f"{ch!r} ({name})", "Unexpected non-Persian script character leaked into prose.")
            )
            break
    return findings


def audit_text(text: str, path_str: str) -> AuditResult:
    def _blank_fence(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    stripped_text = FENCE_RE.sub(_blank_fence, text)
    stripped_text = strip_fn_fa(stripped_text)
    stripped_text = strip_balanced_typst_macros(stripped_text)
    lines = stripped_text.splitlines()
    result = AuditResult(path=path_str, persian_lines=0)

    open_guillemets = 0
    open_parens = 0

    for idx, raw_line in enumerate(lines, 1):
        if BLOCK_ID_LINE_RE.match(raw_line):
            continue
        line = MD_LINK_URL_RE.sub(r"\1", raw_line)
        line = RAW_URL_RE.sub(" ", line)
        line = INLINE_CODE_RE.sub(" ", line)
        line = re.sub(r"</?u>", "", line)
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

        body_no_prefix = re.sub(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+\.\s+)", "", line)
        body_no_latin = re.sub(r"\b[A-Za-z][A-Za-z0-9._-]*\b", " ", body_no_prefix)
        for m in re.finditer(r"(?<![A-Za-z0-9])[0-9]+(?![A-Za-z0-9])", body_no_latin):
            ctx = body_no_latin[max(0, m.start() - 12) : min(len(body_no_latin), m.end() + 12)].strip()
            result.findings.append(
                Finding("WARN", "ascii_digit_in_fa", idx, ctx, "Use Persian digits (۰–۹) in Persian prose instead of ASCII digits.")
            )

    if open_guillemets != 0:
        result.findings.append(Finding("ERROR", "unbalanced_guillemets", len(lines), f"net « - » = {open_guillemets}", "Unbalanced Persian quotation marks («...»)."))
    if open_parens != 0:
        result.findings.append(Finding("WARN", "unbalanced_parens", len(lines), f"net ( - ) = {open_parens}", "Unbalanced parentheses across the document."))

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
    parser.add_argument("-v", "--verbose", action="store_true", help="Show all warnings even when > 20")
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
