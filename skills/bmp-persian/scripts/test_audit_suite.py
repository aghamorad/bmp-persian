#!/usr/bin/env python3
"""Automated regression & quality-assurance test suite for the unified BMP + Persian auditor.

Tests both positive detections (must catch!) and negative guards (must NOT false-positive!)
across natural-persian-prose/scripts/audit_persian.py, bmp-master-translation/scripts/audit_chapters_template.py,
and run_all_gates.py.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BMP_SCRIPTS = Path(__file__).resolve().parent
SHARED_SCRIPTS = Path(__file__).resolve().parents[2] / "natural-persian-prose" / "scripts"
for p in (str(BMP_SCRIPTS), str(SHARED_SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import audit_persian as ap  # noqa: E402
import audit_chapters_template as act  # noqa: E402


class TestBalancedMacroAndDelimiterParsing(unittest.TestCase):
    def test_balanced_typst_en_macro_with_nested_brackets_and_parens(self) -> None:
        raw = "سازمانِ ماگا {{FN_FA: در متنِ اصلی: #en[MAGA (Make America Great Again) \\[2024\\]]}} به قدرت رسید."
        stripped = act.strip_for_parity(raw)
        self.assertNotIn("MAGA", stripped)
        self.assertEqual(act.count_balanced_pairs(stripped, "(", ")"), (0, True))
        self.assertEqual(act.count_balanced_pairs(stripped, "[", "]"), (0, True))

    def test_nested_parens_counted_accurately(self) -> None:
        text = "این (نمونه (تودرتو) است) و تمام."
        self.assertEqual(act.count_balanced_pairs(text, "(", ")"), (2, True))
        unbal = "این (نمونه ناقص است."
        self.assertEqual(act.count_balanced_pairs(unbal, "(", ")"), (0, False))


class TestPersianSyntaxAndComplexPredicateDetectors(unittest.TestCase):
    def _hard_rules(self, text: str) -> set[str]:
        hard, _ = ap.scan_block_rules(text)
        return {r for r, _, _ in hard}

    def _syntax_rules(self, text: str) -> set[str]:
        _, syn = ap.scan_block_rules(text)
        return {r for r, _, _ in syn}

    def test_broken_complex_predicate_seda_caught_and_clean_spared(self) -> None:
        self.assertIn("broken_complex_predicate_seda", self._hard_rules("او صدایِ من را نمی‌زند."))
        self.assertNotIn("broken_complex_predicate_seda", self._hard_rules("او من را صدا نمی‌زند."))

    def test_false_colon_before_indirect_speech_caught_and_direct_spared(self) -> None:
        self.assertIn("false_colon_indirect_speech", self._hard_rules("پدرش گفت: که فردا می‌آید."))
        self.assertNotIn("false_colon_indirect_speech", self._hard_rules("پدرش گفت: فردا می‌آیم."))
        self.assertNotIn("false_colon_indirect_speech", self._hard_rules("پدرش گفت فردا می‌آید."))

    def test_comma_crying_calque_caught(self) -> None:
        self.assertIn("comma_crying_calque", self._hard_rules("گریه می‌کند، چرا رفتی؟"))
        self.assertNotIn("comma_crying_calque", self._hard_rules("با گریه می‌گوید: چرا رفتی؟"))

    def test_post_posed_dialogue_and_thought_tags_caught(self) -> None:
        self.assertIn("post_posed_dialogue_tag", self._syntax_rules("نمی‌خواهم بروم، گفت."))
        self.assertIn("post_posed_thought_tag", self._syntax_rules("شاید اشتباه کردم، فکر کرد."))
        self.assertNotIn("post_posed_dialogue_tag", self._syntax_rules("گفت: نمی‌خواهم بروم."))

    def test_post_verbal_english_tails_caught(self) -> None:
        self.assertIn("post_verbal_tail", self._syntax_rules("پنجره را باز می‌کند برایِ سه تایِ دیگر."))
        self.assertIn("post_verbal_be_inf", self._syntax_rules("روزهایم را می‌گذرانم به نوشتنِ نامه."))
        self.assertIn("post_verbal_ba_farq", self._syntax_rules("همه‌چیز فرق کرده بود با پارسال."))
        self.assertIn("post_verbal_be_complement", self._syntax_rules("نویسنده اشاره کرد به این رویداد."))
        self.assertIn("post_verbal_hangami_tail", self._syntax_rules("در خانه بود هنگامی که زنگ زدند."))

    def test_stranded_double_ke_caught_and_single_ke_spared(self) -> None:
        bad = "این کتاب، که نخستین رمانِ او بود که به هلندی چاپ شد، مهم است."
        good = "این کتاب، که نخستین رمانِ منتشرشدهٔ او به زبانِ هلندی بود، اهمیتِ فراوانی دارد."
        sahabi_coord = "در شگفت می‌شدم از تاریکیِ پیرامونم، که برای چشمانم خوب و آرام‌بخش بود، اما شاید بیشتر برای ذهنم که تاریکی را چیزی بی‌دلیل می‌یافت."
        self.assertIn("stranded_double_ke", self._syntax_rules(bad))
        self.assertNotIn("stranded_double_ke", self._syntax_rules(good))
        self.assertNotIn("stranded_double_ke", self._syntax_rules(sahabi_coord))

    def test_orphaned_ra_inanimate_plural_and_clitic_calques(self) -> None:
        self.assertIn("orphaned_ra_coord", self._syntax_rules("این را مستقیم تویِ چشم‌هایش زل می‌زنی و می‌گویی."))
        self.assertIn("inanimate_plural_verb", self._syntax_rules("سال‌ها به‌سرعت گذشتند و هیچ چیز عوض نشد."))
        self.assertIn("clitic_negaran_montazer", self._hard_rules("مادرم نگرانم است."))
        self.assertIn("sex_kardan_calque", self._hard_rules("آنان با هم سکس کردند."))
        self.assertIn("buye_shenidan_calque", self._hard_rules("بویِ دود را شنید."))
        self.assertIn("zwnj_compound_adverb", self._hard_rules("او همه چیز را به سادگی پذیرفت."))

    def test_clean_idiomatic_persian_has_zero_false_positives(self) -> None:
        clean = (
            "در سالِ ۱۹۵۹، در شصت‌سالگی، در خانهٔ خودش درگذشت. "
            "مادرش با گریه گفت: «پسرِ خوشگل و سالمم دیگر برنمی‌گردد.» "
            "سال‌ها گذشت و او همه‌چیز را به‌سادگی پشتِ سر گذاشت."
        )
        hard, syn = ap.scan_block_rules(clean)
        self.assertEqual(hard, [])
        self.assertEqual(syn, [])

    def test_daryabandari_ragtime_zero_false_positives(self) -> None:
        darya = (
            "سالِ ۱۹۰۲، در نیوروشلِ نیویورک، پدر روی تاجِ سربالاییِ خیابانِ برادویو یک خانه ساخت. "
            "رسم این‌جور بود، و مردم این‌جور زندگی می‌کردند. روی خبرها سرپوش می‌گذاشتند. "
            "هودینی به حرف افتاد. آدمِ بی‌نمکی نبود. گفت: خداحافظ پسرجان، و دستش را دراز کرد. "
            "پسرک گفت: دوک رو خبردار کن. و دوید و رفت."
        )
        hard, syn = ap.scan_block_rules(darya)
        self.assertEqual(hard, [])
        self.assertEqual(syn, [])

    def test_daryabandari_satire_semicolon_consequence_spared(self) -> None:
        satire = (
            "اما بعد دیدند که نه هیچ‌چیزی جایِ پول را نمی‌گیرد؛ بنابراین گفتند هرکس جنس می‌خواهد پول بیاورد جنس ببرد، "
            "هرکس هم قبول ندارد به امانِ خدا. خلاصه دردسرتان ندهم، رومی‌ها و قرطاجنه‌ای‌ها زدند به تیپِ هم و میانشان جنگ شد."
        )
        hard, syn = ap.scan_block_rules(satire)
        self.assertEqual(hard, [])
        self.assertEqual(syn, [])


class TestBMPBookPipelineGates(unittest.TestCase):
    def _build_temp_book(self, tmpdir: Path, en_blocks: str, fa_blocks: str, profile: dict | None = None) -> Path:
        root = Path(tmpdir) / "BMP - Test Book"
        (root / "Editorial Archive" / "Source" / "Tagged Source Blocks").mkdir(parents=True)
        (root / "Editorial Archive" / "Chapter Drafts").mkdir(parents=True)
        (root / "Editorial Archive" / "Introduction and Notes").mkdir(parents=True)
        (root / "Editorial Archive" / "Production").mkdir(parents=True)

        (root / "Editorial Archive" / "Source" / "Tagged Source Blocks" / "01_CH01_Tagged.txt").write_text(en_blocks, encoding="utf-8")
        (root / "Editorial Archive" / "Chapter Drafts" / "01_CH01_Persian.md").write_text(fa_blocks, encoding="utf-8")
        if profile is not None:
            (root / "Editorial Archive" / "Production" / "book_profile.json").write_text(
                json.dumps(profile, ensure_ascii=False), encoding="utf-8"
            )
        return root

    def test_clean_book_passes_all_draft_gates(self) -> None:
        en = (
            "[01_CH01_PDF001_P001]\n"
            "In 1979, she shook her head and walked five miles — without looking back — toward the station.\n\n"
            "[01_CH01_PDF001_P002]\n"
            "She said she was busy and had no idea who wrote the report.\n"
        )
        fa = (
            "[01_CH01_PDF001_P001]\n"
            "در سالِ ۱۹۷۹، سرش را به دو طرف تکان داد و پنج مایل — بی‌آنکه پشتِ سرش را نگاه کند — تا ایستگاه پیاده رفت.\n\n"
            "[01_CH01_PDF001_P002]\n"
            "گفت سرش شلوغ است و اصلاً نمی‌داند گزارش را چه کسی نوشته است.{{FN_FA: در متنِ اصلی: #en[report]}}\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root = self._build_temp_book(Path(td), en, fa, profile={"calendar_policy": "gregorian_lock"})
            res = subprocess.run(
                ["python3", str(BMP_SCRIPTS / "run_all_gates.py"), "--project-root", str(root), "--draft-only", "--strict-syntax", "-v"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)

    def test_parity_headshake_imperial_anchor_fn_and_profile_drift_caught(self) -> None:
        en = (
            "[01_CH01_PDF001_P001]\n"
            "In 1979, Abdul Hamid shook his head and drove three miles to the port.\n\n"
            "[01_CH01_PDF001_P002]\n"
            "The Internet at Bagh has given out. Sadj is gone for now.\n"
        )
        fa = (
            "[01_CH01_PDF001_P001]\n"
            "{{FN_FA: #en[port].}}در سالِ ۱۹۸۰، عبدل حمید سر تکان داد و سه کیلومتر تا بندر راند!\n\n"
            "[01_CH01_PDF001_P002]\n"
            "ساج رفت:\n"
        )
        profile = {
            "calendar_policy": "gregorian_lock",
            "proper_noun_drift_patterns": [{"label": "abdul_hamid_drift", "pattern": r"عبدل\s+حمید"}],
        }
        with tempfile.TemporaryDirectory() as td:
            root = self._build_temp_book(Path(td), en, fa, profile=profile)
            r = act.audit_file(
                "01_CH01",
                root / "Editorial Archive" / "Chapter Drafts",
                root / "Editorial Archive" / "Source" / "Tagged Source Blocks",
                profile,
            )
            parity_joined = " ".join(r["parity_issues"])
            calque_labels = {lbl for lbl, _ in r["calques"]}
            self.assertIn("abdul_hamid_drift", calque_labels)
            self.assertIn("block_start_fn", parity_joined)
            self.assertIn("bare_ltr_fn", parity_joined)
            self.assertIn("bidi_trailing_dot_fn", parity_joined)
            self.assertIn("extra_unprinted_year", parity_joined)
            self.assertIn("imperial_mile_metricated", parity_joined)
            self.assertIn("unprinted_excl", parity_joined)
            self.assertIn("head_shake_ambiguous", parity_joined)
            self.assertIn("dangling_block_colon", parity_joined)
            self.assertTrue(any("short_block_compressed" in w for w in r["completeness_warns"]))

    def test_contextual_shamsi_and_allow_exceptions_respected(self) -> None:
        en = "[01_CH01_PDF001_P001]\nIn April 2018 he returned home.\n"
        fa = "[01_CH01_PDF001_P001]\nدر فروردینِ ۱۳۹۷ به خانه برگشت.\n"
        profile = {"calendar_policy": "contextual_shamsi"}
        with tempfile.TemporaryDirectory() as td:
            root = self._build_temp_book(Path(td), en, fa, profile=profile)
            r = act.audit_file(
                "01_CH01",
                root / "Editorial Archive" / "Chapter Drafts",
                root / "Editorial Archive" / "Source" / "Tagged Source Blocks",
                profile,
            )
            self.assertEqual(r["missing_years"], [])
            self.assertEqual(r["parity_issues"], [])

    def test_allow_exceptions_suppresses_only_documented_block_and_rule(self) -> None:
        en = "[01_CH01_PDF001_P001]\nWait — really?\n"
        fa = "[01_CH01_PDF001_P001]\nصبر کن، واقعاً؟\n"
        profile = {
            "allow_exceptions": [
                {"block_id": "01_CH01_PDF001_P001", "rule": "dash_parity", "reason": "Author-approved pause"}
            ]
        }
        with tempfile.TemporaryDirectory() as td:
            root = self._build_temp_book(Path(td), en, fa, profile=profile)
            r = act.audit_file(
                "01_CH01",
                root / "Editorial Archive" / "Chapter Drafts",
                root / "Editorial Archive" / "Source" / "Tagged Source Blocks",
                profile,
            )
            self.assertEqual(r["parity_issues"], [])

    def test_sliding_window_spares_sov_shift_but_catches_real_drop(self) -> None:
        en_shift = (
            "[01_CH01_PDF001_P001]\n"
            + "Because the archives in Tehran remained sealed for decades after the revolution, historians had to reconstruct the whole story slowly from scattered personal memoirs and diplomatic cables.\n\n"
            + "[01_CH01_PDF001_P002]\n"
            + "Eventually they found the missing letters in London.\n"
        )
        # Shortened P001 because clause moved into P002 (3-block window stays healthy >= 0.78)
        fa_shift = (
            "[01_CH01_PDF001_P001]\n"
            + "از آنجا که بایگانی‌هایِ تهران دهه‌ها پس از انقلاب بسته ماند، مورخان ناچار شدند داستان را از خاطراتِ پراکنده بازسازی کنند.\n\n"
            + "[01_CH01_PDF001_P002]\n"
            + "و سرانجام از دلِ تلگراف‌هایِ دیپلماتیک و اسنادِ پراکنده، نامه‌هایِ گمشده را در لندن پیدا کردند.\n"
        )
        # Real drop in both blocks (window ratio collapses)
        fa_drop = (
            "[01_CH01_PDF001_P001]\n"
            + "بایگانی بسته ماند.\n\n"
            + "[01_CH01_PDF001_P002]\n"
            + "نامه‌ها پیدا شد.\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root_ok = self._build_temp_book(Path(td) / "ok", en_shift, fa_shift)
            r_ok = act.audit_file("01_CH01", root_ok / "Editorial Archive" / "Chapter Drafts", root_ok / "Editorial Archive" / "Source" / "Tagged Source Blocks", {})
            self.assertEqual(r_ok["completeness_warns"], [])

            root_bad = self._build_temp_book(Path(td) / "bad", en_shift, fa_drop)
            r_bad = act.audit_file("01_CH01", root_bad / "Editorial Archive" / "Chapter Drafts", root_bad / "Editorial Archive" / "Source" / "Tagged Source Blocks", {})
            self.assertTrue(any("low_ratio" in w for w in r_bad["completeness_warns"]))

    def test_seam_duplicate_and_prompt_residue_and_apparatus_pipe_caught(self) -> None:
        en = (
            "[01_CH01_PDF001_P001]\nHe walked across the bridge in the rain.\n\n"
            "[01_CH01_PDF001_P002]\nThen he opened the iron gate.\n"
        )
        fa = (
            "[01_CH01_PDF001_P001]\nدر باران از رویِ پلِ قدیمی عبور کرد.\n\n"
            "[01_CH01_PDF001_P002]\nرویِ پلِ قدیمی عبور کرد [Silence Retained] و درِ آهنی را گشود.\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root = self._build_temp_book(Path(td), en, fa)
            (root / "Editorial Archive" / "Introduction and Notes" / "Master Glossary.md").write_text(
                "| فارسی | انگلیسی |\n|---|---|\n| آزمون | test |\n", encoding="utf-8"
            )
            r = act.audit_file("01_CH01", root / "Editorial Archive" / "Chapter Drafts", root / "Editorial Archive" / "Source" / "Tagged Source Blocks", {})
            calque_labels = {lbl for lbl, _ in r["calques"]}
            self.assertIn("dup_page_turn_seam", calque_labels)
            self.assertIn("prompt_residue_en", calque_labels)

            res = subprocess.run(
                ["python3", str(BMP_SCRIPTS / "audit_chapters_template.py"), "--project-root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["apparatus"][0]["pipe_table_lines"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
