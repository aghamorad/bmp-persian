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
SHARED_SCRIPTS = BMP_SCRIPTS.parents[1] / "natural-persian-prose" / "scripts"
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

    def test_register_boundary_scanner_catches_leaks_without_false_positives(self) -> None:
        # 1. Spoken contraction leaking into pure narration -> flagged
        self.assertIn("narration_colloquial_leak", {r for r, _, _ in ap.scan_block_rules("کلارا همین‌طور که راه می‌رفت گوشیش را چک کرد.")[1]})
        # 2. Mixed colloquial + ketabi inside the same dialogue span -> flagged
        self.assertIn("dialogue_register_clash", {r for r, _, _ in ap.scan_block_rules("گفت: اگه بیشتر اینجا بمونی تو هم فرقی نخواهی داشت.")[1]})
        # 3. Pure colloquial dialogue -> zero warnings
        self.assertEqual(ap.scan_block_rules("گفت: اگه بیشتر اینجا بمونی تو هم فرقی نداری.")[1], [])
        # 4. Pure formal dialogue -> zero warnings
        self.assertEqual(ap.scan_block_rules("دکتر گفت: بسیار سپاسگزارم، هرگز فراموش نخواهم کرد.")[1], [])
        # 5. Newsroom cliché جرقه خورد and hormone false friend آندروژن -> caught as hard calques
        self.assertIn("jaraghe_khord", self._hard_rules("حوادثی که با درگیری جرقه خورد."))
        self.assertIn("androgynous_hormone_trap", self._hard_rules("چنان زیبا و آندروژن بود."))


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


class TestBeyondSkillsEngine(unittest.TestCase):
    def test_exemplar_bank_validation_retrieval_and_local_ingest(self) -> None:
        ret_script = BMP_SCRIPTS / "retrieve_exemplars.py"
        # 1. Validate all 24 default exemplars pass audit_persian with 0 errors and 0 warnings
        val = subprocess.run(["python3", str(ret_script), "validate"], capture_output=True, text=True)
        self.assertEqual(val.returncode, 0, f"Exemplar validation failed:\n{val.stdout}\n{val.stderr}")
        self.assertIn("PASS", val.stdout)

        # 2. Retrieve targeted exemplars for a multi-trap English passage
        probe = (
            'Meanwhile, the solemn committee officially resolved that the room felt electric '
            'in her own skin. "Look here," he snapped, forty miles from the station.'
        )
        ret = subprocess.run(
            ["python3", str(ret_script), "retrieve", "--text", probe, "-k", "4", "--format", "json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(ret.returncode, 0, ret.stderr)
        data = json.loads(ret.stdout)
        ids = {ex["id"] for ex in data["exemplars"]}
        self.assertIn("EX24", ids, "Should retrieve English metaphor transcreation exemplar EX24")
        self.assertTrue({"EX04", "EX17", "EX22"} & ids, "Should retrieve dialogue/satire trap exemplars")

        # 3. Local approved block ingestion skips dirty blocks and ingests clean ones
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            en_p = tdp / "CH01_English.md"
            fa_p = tdp / "CH01_Persian.md"
            out_bank = tdp / "local.jsonl"
            en_p.write_text(
                "[CH01_P001]\nThe watchmaker was not without humor and quietly fixed the brass spring before sunrise.\n\n"
                "[CH01_P002]\nThe clerk smelled smoke in the stairwell and heard someone calling his name through the dark.\n",
                encoding="utf-8",
            )
            fa_p.write_text(
                "[CH01_P001]\nساعت‌ساز آدمِ بی‌نمکی نبود و پیش از طلوع فنرِ برنجی را بی‌سروصدا جا انداخت.\n\n"
                "[CH01_P002]\nکارمند بویِ دود را شنید و صدایِ او را می‌زند.\n",
                encoding="utf-8",
            )
            ing = subprocess.run(
                [
                    "python3", str(ret_script), "ingest-approved",
                    "--en", str(en_p), "--fa", str(fa_p),
                    "--out", str(out_bank), "--pole", "kinetic",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ing.returncode, 0, ing.stderr)
            lines = [ln for ln in out_bank.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), 1, "Only clean CH01_P001 should be ingested; dirty CH01_P002 skipped")
            self.assertEqual(json.loads(lines[0])["id"], "LOCAL_CH01_P001")

    def test_golden_20_benchmark_gold_vs_calqued_and_blind_pack(self) -> None:
        bench_script = BMP_SCRIPTS / "score_benchmark.py"
        gold_file = BMP_SCRIPTS.parent / "benchmark" / "reference_gold_fa.md"

        # 1. Gold reference must score 100.0 / 100 with 0 errors, 0 warnings, 0 parity issues, 0 slop
        res_gold = subprocess.run(
            ["python3", str(bench_script), "score", str(gold_file), "--model-name", "Gold", "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res_gold.returncode, 0, res_gold.stderr)
        g = json.loads(res_gold.stdout)
        self.assertEqual(g["overall_score"], 100.0, f"Gold reference did not score 100: {g}")
        self.assertEqual(g["hard_errors"], 0)
        self.assertEqual(g["syntax_warnings"], 0)
        self.assertEqual(g["parity_issues"], 0)
        self.assertEqual(g["slop_hits"], 0)

        # 2. Bad AI-calqued submission must be penalized, ranked below Gold, and anonymized cleanly in blind-pack
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            bad_file = tdp / "WeakAI.md"
            bad_file.write_text(
                "[BM04]\nاگر پل بسته شود فکر کرد. بویِ دود را شنید و صدایِ او را می‌زند.\n\n"
                "[BM12]\nپاسگاه دوازده کیلومتر دورتر بود؛ این یک دژ نبود؛ بلکه یک اتاقک بود.\n\n"
                "[BM19]\nحیاط الکتریکی بود و در پوستِ خودش راحت بود.\n",
                encoding="utf-8",
            )
            res_bad = subprocess.run(
                ["python3", str(bench_script), "score", str(bad_file), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_bad.returncode, 0, res_bad.stderr)
            b = json.loads(res_bad.stdout)
            self.assertLess(b["overall_score"], 20.0)
            self.assertGreater(b["hard_errors"], 0)

            lb_out = tdp / "leaderboard.md"
            cmp_res = subprocess.run(
                ["python3", str(bench_script), "compare", str(gold_file), str(bad_file), "--out", str(lb_out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(cmp_res.returncode, 0, cmp_res.stderr)
            self.assertIn("| 1 | **reference_gold_fa** | **100.0** |", lb_out.read_text(encoding="utf-8"))

            blind_md = tdp / "blind.md"
            blind_key = tdp / "key.json"
            bl_res = subprocess.run(
                [
                    "python3", str(bench_script), "blind-pack",
                    str(gold_file), str(bad_file),
                    "--out", str(blind_md), "--key-out", str(blind_key), "--seed", "7",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bl_res.returncode, 0, bl_res.stderr)
            blind_txt = blind_md.read_text(encoding="utf-8")
            self.assertNotIn("reference_gold_fa", blind_txt)
            self.assertNotIn("WeakAI", blind_txt)
            key_data = json.loads(blind_key.read_text(encoding="utf-8"))
            self.assertEqual(len(key_data), 20)
            self.assertEqual(set(key_data["BM01"].values()), {"reference_gold_fa", "WeakAI"})

    def test_chapter_orchestrator_lifecycle_and_freeze_guard(self) -> None:
        orch = BMP_SCRIPTS / "chapter_orchestrator.py"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "SampleBook"
            # 1. init-book
            r_init = subprocess.run(
                [
                    "python3", str(orch), "init-book",
                    "--project-root", str(root),
                    "--title", "The Harbor Chronicle",
                    "--author", "A. Author",
                    "--pole", "kinetic",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_init.returncode, 0, r_init.stderr)
            self.assertTrue((root / "Editorial Archive" / "Production" / "book_profile.json").is_file())
            self.assertTrue((root / "Editorial Archive" / "Production" / "freeze_manifest.json").is_file())

            # Populate glossary + EN/FA chapters
            (root / "Editorial Archive" / "Introduction and Notes" / "Master Glossary.md").write_text(
                "# Master Glossary\n\n- **Harbor Master**: رئیسِ بندر\n- **Unrelated Term**: واژهٔ بی‌ربط\n",
                encoding="utf-8",
            )
            en_path = root / "Editorial Archive" / "Chapter Drafts" / "CH01_English.md"
            fa_path = root / "Editorial Archive" / "Chapter Drafts" / "CH01_Persian.md"
            en_path.write_text(
                '[CH01_P001]\nThe Harbor Master was not without humor. "Look here," he snapped.\n\n'
                "[CH01_P002]\nAt midnight they dusted him off and left him at the station.\n",
                encoding="utf-8",
            )
            # First write a dirty FA draft (contains broken complex predicate error) to test freeze refusal
            fa_path.write_text(
                "[CH01_P001]\nرئیسِ بندر آدمِ بی‌نمکی نبود و صدایِ او را می‌زند.\n\n"
                "[CH01_P002]\nنیمه‌شب گردوخاکش را تکاندند و در ایستگاه رهایش کردند.\n",
                encoding="utf-8",
            )

            # 2. prepare-slice matches Harbor Master (and excludes Unrelated Term) + pulls exemplars
            r_prep = subprocess.run(
                ["python3", str(orch), "prepare-slice", "--project-root", str(root), "--chapter", "CH01", "-k", "3"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_prep.returncode, 0, r_prep.stderr)
            brief_txt = (root / "Editorial Archive" / "Production" / "Briefs" / "CH01_brief.md").read_text(encoding="utf-8")
            self.assertIn("Harbor Master -> رئیسِ بندر", brief_txt)
            self.assertNotIn("Unrelated Term", brief_txt)
            self.assertIn("Dynamic Chapter Style Exemplars", brief_txt)

            # 3. freeze MUST refuse dirty CH01_P001
            r_refuse = subprocess.run(
                ["python3", str(orch), "freeze", "--project-root", str(root), "--chapter", "CH01"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r_refuse.returncode, 0, "Freeze should refuse dirty block with audit_persian hard error")

            # Fix CH01_P001 -> freeze succeeds & saves snapshot
            fa_path.write_text(
                "[CH01_P001]\nرئیسِ بندر آدمِ بی‌نمکی نبود و توپید: «اینجا را ببین.»\n\n"
                "[CH01_P002]\nنیمه‌شب گردوخاکش را تکاندند و در ایستگاه رهایش کردند.\n",
                encoding="utf-8",
            )
            r_freeze = subprocess.run(
                ["python3", str(orch), "freeze", "--project-root", str(root), "--chapter", "CH01", "--note", "Approved"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_freeze.returncode, 0, r_freeze.stderr)
            snaps = list((root / "Editorial Archive" / "Snapshots").glob("CH01_Persian_*.md"))
            self.assertEqual(len(snaps), 1)

            # 4. verify-freeze passes cleanly
            r_vf_ok = subprocess.run(
                ["python3", str(orch), "verify-freeze", "--project-root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_vf_ok.returncode, 0, r_vf_ok.stdout)

            # 5. Unauthorized edit to frozen block -> BOTH verify-freeze and run_all_gates catch it!
            fa_path.write_text(
                "[CH01_P001]\nرئیسِ بندر تغییرِ غیرمجاز کرد.\n\n"
                "[CH01_P002]\nنیمه‌شب گردوخاکش را تکاندند و در ایستگاه رهایش کردند.\n",
                encoding="utf-8",
            )
            r_vf_bad = subprocess.run(
                ["python3", str(orch), "verify-freeze", "--project-root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r_vf_bad.returncode, 0)
            self.assertIn("MODIFIED_FROZEN_BLOCK", r_vf_bad.stdout)

            r_gates = subprocess.run(
                ["python3", str(BMP_SCRIPTS / "run_all_gates.py"), "--project-root", str(root), "--draft-only"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r_gates.returncode, 0, "run_all_gates.py must fail when a frozen block was modified")

            # 6. Deliberate unfreeze restores clean verify-freeze + status dashboard works
            r_un = subprocess.run(
                [
                    "python3", str(orch), "unfreeze",
                    "--project-root", str(root), "--chapter", "CH01",
                    "--blocks", "CH01_P001", "--reason", "deliberate revision",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_un.returncode, 0, r_un.stderr)
            r_vf_after = subprocess.run(
                ["python3", str(orch), "verify-freeze", "--project-root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_vf_after.returncode, 0, r_vf_after.stdout)

            r_stat = subprocess.run(
                ["python3", str(orch), "status", "--project-root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_stat.returncode, 0, r_stat.stderr)
            self.assertIn("The Harbor Chronicle", r_stat.stdout)
            self.assertIn("1/2", r_stat.stdout)

    def test_english_skeleton_translationese_cluster_detectors_and_false_positive_guards(self) -> None:
        # Must catch all 5 English-Skeleton Cluster rules
        bad_cluster = (
            "در سدهٔ نوزدهم، تداعی‌هایِ این واژه سیاسی و، بالاتر از همه، نژادی بود "
            "و با تعریفِ سنتیِ یهودیان در تضاد قرار می‌گرفت. "
            "اما یک پرسش، به‌ویژه، می‌توانست نگهبانان را خبر کند. "
            "همچون روزِ روشن است که این طرح شکست می‌خورد."
        )
        _, syn = ap.scan_block_rules(bad_cluster)
        syn_ids = {r for r, _, _ in syn}
        self.assertIn("english_comma_after_va", syn_ids)
        self.assertIn("balatar_az_hame_calque", syn_ids)
        self.assertIn("comma_wedged_adverb", syn_ids)
        self.assertIn("bureaucratic_gharar_compound", syn_ids)
        self.assertIn("hamchon_rooz_roshan", syn_ids)

        # Must NOT false-positive on words ending in و (ماکس نوردائو،) or clean Ashouri Persian
        clean_rewritten = (
            "این واژه در سدهٔ نوزدهم بارِ معناییِ سیاسی و پیش از هر چیز نژادی داشت "
            "و به همین سبب با تعریفِ سنتیِ یهودیان، یعنی جامعه‌ای از مؤمنانِ یک دین، ناسازگار بود. "
            "ماکس نوردائو، دستِ راستِ هرتسل، در سالِ ۱۹۰۳ چنین نوشت. "
            "مثلِ روز روشن است که این طرح شکست می‌خورد."
        )
        hard_ok, syn_ok = ap.scan_block_rules(clean_rewritten)
        self.assertEqual(hard_ok, [], f"Unexpected hard errors on clean Persian: {hard_ok}")
        self.assertEqual(syn_ok, [], f"Unexpected syntax warnings on clean Persian: {syn_ok}")

    def test_two_brain_review_signoff_gate_and_stale_invalidation(self) -> None:
        orch = BMP_SCRIPTS / "chapter_orchestrator.py"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "TwoBrainBook"
            subprocess.run(
                ["python3", str(orch), "init-book", "--project-root", str(root), "--title", "Test Book", "--pole", "kinetic"],
                check=True, capture_output=True, text=True,
            )
            fa_path = root / "Editorial Archive" / "Chapter Drafts" / "01_CH01_Persian.md"
            fa_path.write_text("[01_CH01_P001]\nاین واژه بارِ معناییِ سیاسی و پیش از هر چیز نژادی داشت.\n", encoding="utf-8")

            # 1. verify-reviews MUST fail before blind-critic & bilingual-verify are recorded
            r_miss = subprocess.run(["python3", str(orch), "verify-reviews", "--project-root", str(root)], capture_output=True, text=True)
            self.assertNotEqual(r_miss.returncode, 0)
            self.assertIn("MISSING_REVIEW", r_miss.stdout)

            # 2. Record both roles -> verify-reviews passes
            for role in ("blind-critic", "bilingual-verify"):
                r_rec = subprocess.run(
                    ["python3", str(orch), "record-review", "--project-root", str(root), "--chapter", "01_CH01", "--role", role, "--note", "Clean"],
                    capture_output=True, text=True,
                )
                self.assertEqual(r_rec.returncode, 0, r_rec.stderr)

            r_pass = subprocess.run(["python3", str(orch), "verify-reviews", "--project-root", str(root)], capture_output=True, text=True)
            self.assertEqual(r_pass.returncode, 0, r_pass.stdout)

            # 3. Editing the chapter afterward MUST automatically invalidate reviews (STALE_REVIEW)
            fa_path.write_text("[01_CH01_P001]\nاین واژه بارِ معناییِ تازه‌ای یافت.\n", encoding="utf-8")
            r_stale = subprocess.run(["python3", str(orch), "verify-reviews", "--project-root", str(root)], capture_output=True, text=True)
            self.assertNotEqual(r_stale.returncode, 0)
            self.assertIn("STALE_REVIEW", r_stale.stdout)

    def test_typst_breathing_room_caption_and_toc_gate(self) -> None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("verify_release", BMP_SCRIPTS / "verify_release.py")
        assert spec and spec.loader
        vr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vr)

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            bad_typ = tdp / "Bad.typ"
            bad_typ.write_text(
                '// نشرِ هیولایِ خوش‌خیم\n'
                '#set page(header: context { [H] })\n'
                '#set par(justify: true, leading: 1.22em, spacing: 1.22em, first-line-indent: (amount: 1.5em, all: true))\n'
                '#set par(leading: 0.55em)\n#heading[فهرستِ مطالب]\n#block(above: 0.34em, below: 0.42em)[TOC]\n'
                '#block(above: 0.6em, below: 0.85em)[\n  #align(center)[\n    #image("x.png")\n    #v(6pt)\n    #text(size: 9.5pt)[تصویر ۱]\n  ]\n]\n',
                encoding="utf-8",
            )
            fails: list[str] = []
            vr.audit_typst_breathing_room([bad_typ], fails)
            joined = "\n".join(fails)
            self.assertIn("Tight paragraph spacing", joined)
            self.assertIn("Cramped Persian line leading", joined)
            self.assertIn("align.where(alignment: center)", joined)
            self.assertIn("heading.where(level: 1)", joined)
            self.assertIn("Cramped/inverted figure caption spacing", joined)
            self.assertIn("Crammed TOC", joined)
            self.assertIn("نشرِ هیولایِ خوش‌خیم", joined)

            good_typ = tdp / "Good.typ"
            good_typ.write_text(
                '// هیولایِ خوش‌خیم\n'
                '#set page(header: context { let x = query(heading.where(level: 1)); [H] })\n'
                '#set par(justify: true, leading: 1.38em, spacing: 1.72em, first-line-indent: (amount: 1.5em, all: true))\n'
                '#show align.where(alignment: center): set par(justify: false, first-line-indent: 0pt)\n'
                '#set par(leading: 1.15em)\n#heading[فهرستِ مطالب]\n#block(above: 1.12em, below: 1.22em)[TOC]\n'
                '#block(above: 1.45em, below: 2.35em)[\n  #align(center)[\n    #block(above: 0pt, below: 0.65em)[#image("x.png")]\n    #pad(x: 1.8em)[#text(size: 9.6pt)[تصویر ۱]]\n  ]\n]\n',
                encoding="utf-8",
            )
            clean_fails: list[str] = []
            vr.audit_typst_breathing_room([good_typ], clean_fails)
            self.assertEqual(clean_fails, [])

    def test_rev22_pop_culture_and_hidden_calque_detectors(self) -> None:
        bad = (
            "و گاردِ ساحلی رویِ ماهواره تماشا می‌کرد و وقتی گوشی را برداشت که کمی بازیِ مار کند.\n"
            "می‌گوید: چیزایِ بدتری از پاندمی‌ای که دنیایِ آشنامونو ویران کرده هست که آدم نگرانشون باشه.\n"
            "خودش بزرگش کرده بود که به چیزی که هست افتخار کند.\n"
            "تابستان فقط فصلِ پاسیو نیست.\n"
        )
        hard, syn = ap.scan_block_rules(bad)
        rules = {r for r, _, _ in hard + syn}
        self.assertIn("pop_culture_overtranslation", rules)
        self.assertIn("existential_worse_split", rules)
        self.assertIn("purposive_raised_to_calque", rules)
        self.assertIn("who_what_copula_calque", rules)

        good = (
            "و بِی‌واچ رویِ ماهواره تماشا می‌کرد و وقتی گوشی را برداشت که کمی اسنیک بازی کند.\n"
            "می‌گوید: غصه‌هایِ بدتر از یه پاندمی که دنیایِ همیشگیمونو زیرورو کرده هم هست.\n"
            "طوری بارش آورده بود که به خودش افتخار کند.\n"
            "تابستان فقط فصلِ کافه‌تراس نیست.\n"
        )
        hard_g, syn_g = ap.scan_block_rules(good)
        self.assertEqual(hard_g + syn_g, [])

    def test_rev23_ear_calque_essay_speak_and_homograph_detectors(self) -> None:
        bad = (
            "می‌داند لقبش برایِ مسخره کردن است.\n"
            "ملغمه‌ای از «به‌مقتضای»ها و «علی‌الظاهر»ها برایِ او می‌نوشت.\n"
            "آن لبخندِ دل‌زن و تچ‌تچ کردنش رویِ اعصاب بود.\n"
            "با حوصله دانه به دانه پرش می‌کنند.\n"
            "او یک بالارویِ اجتماعی است که سایه‌به‌سایهٔ یک دکتر می‌رفت.\n"
        )
        hard, syn = ap.scan_block_rules(bad)
        rules = {r for r, _, _ in hard + syn}
        self.assertIn("baraye_infinitive_ast_calque", rules)
        self.assertIn("western_essay_speak_calque", rules)
        self.assertIn("nonword_delzan_tachtach", rules)
        self.assertIn("homograph_poresh_mikonand", rules)

        good = (
            "می‌داند با این لقب مسخره‌اش می‌کنند.\n"
            "ملغمه‌ای از «دِرفور»ها و «اَپِرِنتلی»ها برایِ او می‌نوشت.\n"
            "آن لبخندِ دل‌زننده و تَقِّ زبانش رویِ اعصاب بود.\n"
            "با حوصله دانه به دانه پُرش می‌کنند.\n"
            "او یک سوشال کلایمر است که کنارِ دستِ یک دکتر کارآموزی می‌کرد.\n"
        )
        hard_g, syn_g = ap.scan_block_rules(good)
        self.assertEqual(hard_g + syn_g, [])

    def test_strict_epub_namespace_and_structure_gate(self) -> None:
        import importlib.util, zipfile
        spec = importlib.util.spec_from_file_location("verify_release", BMP_SCRIPTS / "verify_release.py")
        assert spec and spec.loader
        vr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vr)

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            bad_ep = tdp / "broken_ns.epub"
            with zipfile.ZipFile(bad_ep, "w") as zf:
                zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
                zf.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
                zf.writestr("OEBPS/content.opf", '<?xml version="1.0"?><package xmlns="http://www.idpf.org/opf" version="3.0"><metadata/><manifest/><spine/></package>')
            fails: list[str] = []
            vr.audit_epub_strict(bad_ep, fails, require_rtl=True)
            self.assertTrue(any("http://www.idpf.org/2007/opf" in f for f in fails), fails)

            good_ep = tdp / "valid.epub"
            with zipfile.ZipFile(good_ep, "w") as zf:
                zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
                zf.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
                zf.writestr("OEBPS/nav.xhtml", '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><body/></html>')
                zf.writestr("OEBPS/ch01.xhtml", '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><body/></html>')
                zf.writestr(
                    "OEBPS/content.opf",
                    '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">'
                    '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">urn:uuid:1</dc:identifier></metadata>'
                    '<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
                    '<item id="ch01" href="ch01.xhtml" media-type="application/xhtml+xml"/></manifest>'
                    '<spine page-progression-direction="rtl"><itemref idref="ch01"/></spine></package>',
                )
            ok_fails: list[str] = []
            vr.audit_epub_strict(good_ep, ok_fails, require_rtl=True)
            self.assertEqual(ok_fails, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
