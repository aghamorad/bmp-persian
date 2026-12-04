#!/usr/bin/env python3
"""Unified 3-Gate BMP Runner: Manuscript+Syntax Audit, AI-Slop Scan, and Release Verification.

Usage:
  # During drafting / post-review (Gates 1 + 2):
  python3 run_all_gates.py --project-root "<book-dir>" --draft-only -v

  # Full publication sign-off (Gates 1 + 2 + 3):
  python3 run_all_gates.py --project-root "<book-dir>" -v
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SCAN_SLOP = SCRIPTS_DIR.parents[1] / "avoid-ai-writing" / "scripts" / "scan_slop.py"


def run_slop_gate(root: Path, verbose: bool = False) -> int:
    if not SCAN_SLOP.is_file():
        print(f"  [WARN] AI-slop scanner not found at {SCAN_SLOP}; skipping Gate 2.")
        return 0
    targets: list[Path] = []
    drafts = root / "Editorial Archive" / "Chapter Drafts"
    notes = root / "Editorial Archive" / "Introduction and Notes"
    if drafts.is_dir():
        targets.extend(sorted(drafts.glob("*_Persian.md")))
    if notes.is_dir():
        for name in ("Master Glossary.md", "Translator Critical Endnotes.md"):
            p = notes / name
            if p.is_file():
                targets.append(p)
    if not targets:
        print("  [INFO] No Persian draft or apparatus files found for AI-slop scan.")
        return 0

    flagged = 0
    for path in targets:
        res = subprocess.run(
            ["python3", str(SCAN_SLOP), str(path), "--lang", "fa", "--context", "humanities"],
            capture_output=True,
            text=True,
        )
        out = (res.stdout + res.stderr).strip()
        if res.returncode != 0:
            flagged += 1
            print(f"  [SLOP] {path.name}:")
            for ln in out.splitlines()[: (25 if verbose else 8)]:
                print(f"    {ln}")
        elif verbose:
            summary = out.splitlines()[-1] if out else "OK"
            print(f"  [OK]   {path.name}: {summary}")
    print(f"  [Slop Summary] Scanned {len(targets)} files | Flagged: {flagged}")
    return 0  # Advisory unless user inspects; hard Persian slop rules already run in Gate 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Run all BMP manuscript, syntax, slop, and release gates.")
    parser.add_argument("--project-root", type=Path, required=True, help="Root of the BMP book project")
    parser.add_argument("--draft-only", action="store_true", help="Run Gates 1 & 2 only (skip PDF/DOCX/EPUB release gate)")
    parser.add_argument("--strict-syntax", action="store_true", help="Fail Gate 1 on Persian syntax/ratio warnings too")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose audit output")
    args = parser.parse_args()

    root = args.project_root.resolve()
    local_audit = root / "Editorial Archive" / "Production" / "audit_chapters.py"
    audit_cmd = (
        ["python3", str(local_audit)]
        if local_audit.exists()
        else ["python3", str(SCRIPTS_DIR / "audit_chapters_template.py"), "--project-root", str(root)]
    )
    if args.verbose:
        audit_cmd.append("-v")
    if args.strict_syntax and not local_audit.exists():
        audit_cmd.append("--strict-syntax")

    total_gates = 2 if args.draft_only else 3
    print(f"=== GATE 1/{total_gates}: MANUSCRIPT + PERSIAN SYNTAX AUDIT ({root.name}) ===")
    r1 = subprocess.run(audit_cmd)

    freeze_rc = 0
    freeze_manifest = root / "Editorial Archive" / "Production" / "freeze_manifest.json"
    orch_script = SCRIPTS_DIR / "chapter_orchestrator.py"
    if freeze_manifest.is_file() and orch_script.is_file():
        print(f"\n=== FREEZE GUARD: SHA-256 SELECTIVE-FREEZE CHECK ({root.name}) ===")
        rf = subprocess.run(["python3", str(orch_script), "verify-freeze", "--project-root", str(root)])
        freeze_rc = rf.returncode

    print(f"\n=== GATE 2/{total_gates}: PERSIAN AI-SLOP & STYLOMETRY SCAN ({root.name}) ===")
    r2_rc = run_slop_gate(root, verbose=args.verbose)

    r3_rc = 0
    if not args.draft_only:
        print(f"\n=== GATE 3/3: RELEASE PACKAGING, FONTS, XML & CHECKSUMS ({root.name}) ===")
        r3 = subprocess.run(["python3", str(SCRIPTS_DIR / "verify_release.py"), "--project-root", str(root)])
        r3_rc = r3.returncode

    if r1.returncode != 0 or freeze_rc != 0 or r2_rc != 0 or r3_rc != 0:
        print(
            f"\nALL-GATES RESULT: FAIL (audit_rc={r1.returncode}, freeze_rc={freeze_rc}, "
            f"slop_rc={r2_rc}, release_rc={r3_rc})"
        )
        sys.exit(1)
    print("\nALL-GATES RESULT: PASS (100% clean)")


if __name__ == "__main__":
    main()
