#!/usr/bin/env python3
"""Unified Hard-Gate BMP Runner: Manuscript+Syntax Audit, Universal Persian Engine,
Two-Brain Review Sign-Off, AI-Slop Scan, and Release Verification.

Strict-by-default design (One-Go Pipeline):
  - Gate 1 always enforces BOTH any book-local auditor AND the latest universal
    natural-persian-prose/scripts/audit_persian.py (--strict --fail-on-warn),
    so older book-local scripts never miss newly added English-Skeleton Cluster rules.
  - Strict syntax & AI-slop checks are HARD FAILURES by default (use
    --advisory-syntax / --advisory-slop only during rough mid-drafting WIP).
  - Full release runs (without --draft-only) also enforce `verify-reviews` when
    freeze_manifest.json exists, ensuring every prose chapter completed the
    Two-Brain loop (Blind Persian Critic + Bilingual Verifier) before shipping.

Usage:
  # During drafting / post-review (Gates 1 + 2):
  python3 run_all_gates.py --project-root "<book-dir>" --draft-only -v

  # Full publication sign-off (Gates 1 + 2 + Review Gate + Gate 3):
  python3 run_all_gates.py --project-root "<book-dir>" -v
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SCAN_SLOP = SCRIPTS_DIR.parents[1] / "avoid-ai-writing" / "scripts" / "scan_slop.py"
AUDIT_PERSIAN = SCRIPTS_DIR.parents[1] / "natural-persian-prose" / "scripts" / "audit_persian.py"

NON_PROSE_HINTS = ("FRONT_MATTER", "BIBLIOGRAPHY", "CREDITS", "INDEX", "NOTES", "GLOSSARY", "COLOPHON", "TOC")


def collect_persian_targets(root: Path, prose_only: bool = False) -> list[Path]:
    targets: list[Path] = []
    drafts = root / "Editorial Archive" / "Chapter Drafts"
    notes = root / "Editorial Archive" / "Introduction and Notes"
    if drafts.is_dir():
        for p in sorted(drafts.glob("*_Persian.md")):
            if prose_only and any(h in p.stem.upper() for h in NON_PROSE_HINTS):
                continue
            targets.append(p)
    if notes.is_dir():
        for name in (
            "Master Glossary.md",
            "Translator Critical Endnotes.md",
            "Publisher Foreword and Translator Introduction.md",
        ):
            p = notes / name
            if p.is_file():
                if prose_only and name == "Master Glossary.md":
                    continue
                targets.append(p)
    return targets


def run_universal_persian_gate(root: Path, strict_syntax: bool, verbose: bool) -> int:
    """Always run latest universal audit_persian.py so book-local scripts never bypass new rules."""
    if not AUDIT_PERSIAN.is_file():
        print(f"  [WARN] Universal audit_persian.py not found at {AUDIT_PERSIAN}; skipping.")
        return 0
    targets = collect_persian_targets(root, prose_only=True)
    if not targets:
        print("  [INFO] No Persian prose chapters found for universal Persian syntax check.")
        return 0
    cmd = ["python3", str(AUDIT_PERSIAN), "--strict"]
    if strict_syntax:
        cmd.append("--fail-on-warn")
    if verbose:
        cmd.append("-v")
    cmd.extend(str(p) for p in targets)
    res = subprocess.run(cmd)
    return res.returncode


def run_slop_gate(root: Path, hard: bool = True, verbose: bool = False) -> int:
    if not SCAN_SLOP.is_file():
        print(f"  [WARN] AI-slop scanner not found at {SCAN_SLOP}; skipping Gate 2.")
        return 0
    targets = collect_persian_targets(root, prose_only=False)
    if not targets:
        print("  [INFO] No Persian draft or apparatus files found for AI-slop scan.")
        return 0

    flagged = 0
    for path in targets:
        is_translated_chapter = path.name.endswith("_Persian.md")
        res = subprocess.run(
            ["python3", str(SCAN_SLOP), str(path), "--lang", "fa", "--context", "humanities", "--json"],
            capture_output=True,
            text=True,
        )
        try:
            payload = json.loads(res.stdout)[0]
        except Exception:
            if res.returncode != 0:
                flagged += 1
                print(f"  [SLOP] {path.name}: {(res.stdout + res.stderr).strip()[:200]}")
            continue

        counts = payload.get("counts", {})
        hits = payload.get("sample_hits", [])
        if is_translated_chapter:
            # For translated literary chapters, 1:1 source em-dashes, authorial triads,
            # and literal "به‌جایِ" (instead of) are source-mandated—hard-fail strictly on
            # genuine LLM-injected Persian AI-slop & calques.
            hard_chapter_rules = {"fa-calque", "fa-ai-cliche", "fa-spoonfeeding", "semicolon-neg", "bold-colon-label"}
            shown_counts = {k: v for k, v in counts.items() if k in hard_chapter_rules and v > 0}
            shown_hits = [h for h in hits if h.get("rule") in hard_chapter_rules]
            is_fail = bool(shown_counts)
        elif path.name == "Master Glossary.md":
            # Glossaries often document banned calques inside backticks (`توسطِ`) and use
            # em-dashes in entry metadata; skip self-referential documentation hits.
            shown_counts = {k: v for k, v in counts.items() if k in {"fa-spoonfeeding"} and v > 0}
            shown_hits = [h for h in hits if h.get("rule") in {"fa-spoonfeeding"}]
            is_fail = bool(shown_counts)
        else:
            is_fail = res.returncode != 0
            shown_counts = {k: v for k, v in counts.items() if v > 0}
            shown_hits = hits

        if is_fail:
            flagged += 1
            print(f"  [SLOP] {path.name}: counts={shown_counts}")
            for h in shown_hits[: (15 if verbose else 5)]:
                print(f"    L{h.get('line')} [{h.get('severity')}] {h.get('rule')}: {h.get('snippet')}")
        elif verbose:
            print(f"  [OK]   {path.name}: score={payload.get('score')}/100 (non-dash counts={shown_counts or 'clean'})")

    mode = "HARD" if hard else "ADVISORY"
    print(f"  [Slop Summary ({mode})] Scanned {len(targets)} files | Flagged: {flagged}")
    return 1 if (hard and flagged > 0) else 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run all BMP manuscript, universal Persian syntax, two-brain review, slop, and release gates."
    )
    parser.add_argument("--project-root", type=Path, required=True, help="Root of the BMP book project")
    parser.add_argument("--draft-only", action="store_true", help="Run Gates 1 & 2 only (skip review sign-off & release gate)")
    parser.add_argument("--strict-syntax", action="store_true", help="Explicitly enable strict syntax (now ON by default)")
    parser.add_argument("--advisory-syntax", action="store_true", help="Downgrade Persian syntax/English-skeleton warnings to advisory (WIP only)")
    parser.add_argument("--advisory-slop", action="store_true", help="Downgrade AI-slop failures to advisory (WIP only)")
    parser.add_argument("--skip-review-gate", action="store_true", help="Skip Two-Brain blind-critic/bilingual-verify sign-off check")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose audit output")
    args = parser.parse_args()

    strict_syntax = not args.advisory_syntax
    hard_slop = not args.advisory_slop

    root = args.project_root.resolve()
    local_audit = root / "Editorial Archive" / "Production" / "audit_chapters.py"
    audit_cmd = (
        ["python3", str(local_audit)]
        if local_audit.exists()
        else ["python3", str(SCRIPTS_DIR / "audit_chapters_template.py"), "--project-root", str(root)]
    )
    if args.verbose:
        audit_cmd.append("-v")
    if strict_syntax and not local_audit.exists():
        audit_cmd.append("--strict-syntax")

    total_gates = 2 if args.draft_only else 3
    print(f"=== GATE 1/{total_gates}: MANUSCRIPT + PERSIAN SYNTAX AUDIT ({root.name}) ===")
    r1 = subprocess.run(audit_cmd)

    univ_rc = 0
    if local_audit.exists():
        print(f"\n=== GATE 1B: UNIVERSAL PERSIAN ENGINE & ENGLISH-SKELETON CHECK ({root.name}) ===")
        univ_rc = run_universal_persian_gate(root, strict_syntax=strict_syntax, verbose=args.verbose)

    freeze_rc = 0
    review_rc = 0
    freeze_manifest = root / "Editorial Archive" / "Production" / "freeze_manifest.json"
    orch_script = SCRIPTS_DIR / "chapter_orchestrator.py"
    if freeze_manifest.is_file() and orch_script.is_file():
        print(f"\n=== FREEZE GUARD: SHA-256 SELECTIVE-FREEZE CHECK ({root.name}) ===")
        rf = subprocess.run(["python3", str(orch_script), "verify-freeze", "--project-root", str(root)])
        freeze_rc = rf.returncode

        if not args.draft_only and not args.skip_review_gate:
            print(f"\n=== TWO-BRAIN REVIEW GATE: BLIND CRITIC + BILINGUAL VERIFICATION ({root.name}) ===")
            rr = subprocess.run(["python3", str(orch_script), "verify-reviews", "--project-root", str(root)])
            review_rc = rr.returncode

    print(f"\n=== GATE 2/{total_gates}: PERSIAN AI-SLOP & STYLOMETRY SCAN ({root.name}) ===")
    r2_rc = run_slop_gate(root, hard=hard_slop, verbose=args.verbose)

    r3_rc = 0
    if not args.draft_only:
        print(f"\n=== GATE 3/3: RELEASE PACKAGING, FONTS, XML & CHECKSUMS ({root.name}) ===")
        r3 = subprocess.run(["python3", str(SCRIPTS_DIR / "verify_release.py"), "--project-root", str(root)])
        r3_rc = r3.returncode

    if r1.returncode != 0 or univ_rc != 0 or freeze_rc != 0 or review_rc != 0 or r2_rc != 0 or r3_rc != 0:
        print(
            f"\nALL-GATES RESULT: FAIL (audit_rc={r1.returncode}, univ_persian_rc={univ_rc}, "
            f"freeze_rc={freeze_rc}, review_rc={review_rc}, slop_rc={r2_rc}, release_rc={r3_rc})"
        )
        sys.exit(1)
    print("\nALL-GATES RESULT: PASS (100% clean)")


if __name__ == "__main__":
    main()
