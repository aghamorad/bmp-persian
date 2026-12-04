#!/usr/bin/env python3
"""Self-linter, privacy guard & regression test harness for the BMP Persian repository.

Verifies:
  1. All Python audit/release/slop scripts compile cleanly.
  2. Core SKILL.md files stay under strict byte ceilings (preventing append-only bloat).
  3. Zero broken local Markdown links inside skills/.
  4. Zero reappearance of resolved contradictions or private machine paths.
  5. Full automated regression test suite (test_audit_suite.py) passes 100%.
"""
from __future__ import annotations

import py_compile
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_ROOT = REPO_ROOT / "skills"

SKILL_BYTE_BUDGETS: dict[Path, int] = {
    SKILLS_ROOT / "bmp-persian" / "SKILL.md": 14_000,
    SKILLS_ROOT / "natural-persian-prose" / "SKILL.md": 16_000,
}

TARGET_SCRIPTS = [
    SKILLS_ROOT / "natural-persian-prose" / "scripts" / "audit_persian.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "audit_chapters_template.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "verify_release.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "run_all_gates.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "retrieve_exemplars.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "score_benchmark.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "chapter_orchestrator.py",
    SKILLS_ROOT / "bmp-persian" / "scripts" / "test_audit_suite.py",
    SKILLS_ROOT / "avoid-ai-writing" / "scripts" / "scan_slop.py",
]

NEG_MARKERS = (
    "never", "ban", "avoid", "purge", "eliminate", "replace", "block", "not ",
    "calque", "slop", "wrong", "bad", "drift", "cliché", "cliche", "err-",
    "->", "→", "instead of", "rather than", "پرهیز", "حذف", "ممنوع", "هرگز",
)

BANNED_IN_POSITIVE = [
    ("be_shekl_adv", re.compile(r"به\s+شکلی\s+[آ-ی]")),
    ("spaced_hameh_chiz", re.compile(r"(?<![آا-ی\u200c])(?:همه|هیچ)\s+چیز(?![آا-ی\u200c])")),
    ("mabni_bar", re.compile(r"مبنی\s+بر")),
]

FORBIDDEN_CONTRADICTIONS = [
    ("superseded_err025_relocate", re.compile(r"relocate to sentence-ending blocks|attach it to the block where the sentence finishes", re.I)),
    ("hardcoded_moser_typ", re.compile(r"Moser Apparatus\.typ")),
]

PRIVATE_PATH_RE = re.compile(r"/Users/[A-Za-z0-9_.-]+|/Volumes/SANDISK|/opt/homebrew/bin/qpdf", re.I)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def check_local_links(md_path: Path, text: str) -> list[str]:
    errs: list[str] = []
    for m in MD_LINK_RE.finditer(text):
        target = m.group(1).strip().split("#")[0]
        if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
            continue
        resolved = Path(target) if target.startswith("/") else (md_path.parent / target)
        if not resolved.exists():
            errs.append(f"{md_path.relative_to(REPO_ROOT)}: broken link -> {target}")
    return errs


def main() -> None:
    failures: list[str] = []

    print("=== 1/4: PYTHON SCRIPT COMPILE CHECK ===")
    for script in TARGET_SCRIPTS:
        if not script.exists():
            failures.append(f"Missing required script: {script}")
            continue
        try:
            py_compile.compile(str(script), doraise=True)
            print(f"  [PY OK] {script.relative_to(REPO_ROOT)}")
        except py_compile.PyCompileError as e:
            failures.append(f"Syntax error in {script}: {e}")

    print("\n=== 2/4: SKILL BYTE BUDGETS, LINKS & CONTRADICTION CHECK ===")
    for md, max_bytes in SKILL_BYTE_BUDGETS.items():
        if not md.exists():
            failures.append(f"Missing required skill: {md}")
            continue
        raw = md.read_bytes()
        text = raw.decode("utf-8")
        size = len(raw)
        rel = md.relative_to(REPO_ROOT)
        status = "OK" if size <= max_bytes else "OVER"
        print(f"  [{status:4s}] {str(rel):42s} {size:6d} / {max_bytes:6d} bytes")
        if size > max_bytes:
            failures.append(f"{rel} exceeds byte budget ({size} > {max_bytes})")

        failures.extend(check_local_links(md, text))
        for lbl, rx in FORBIDDEN_CONTRADICTIONS:
            if rx.search(text):
                failures.append(f"{rel}: forbidden text [{lbl}]")

        for lineno, line in enumerate(text.splitlines(), 1):
            low = line.lower()
            if any(m in low for m in NEG_MARKERS):
                continue
            for lbl, rx in BANNED_IN_POSITIVE:
                if rx.search(line):
                    failures.append(f"{rel}:{lineno} [{lbl}] in positive prose: {line[:120]}")

    print("\n=== 3/4: PORTABILITY & PRIVACY SCAN (ZERO LOCAL MACHINE PATHS) ===")
    scan_files = list((SKILLS_ROOT / "bmp-persian").rglob("*")) + list((SKILLS_ROOT / "natural-persian-prose").rglob("*"))
    scan_files += [REPO_ROOT / "README.md", REPO_ROOT / "AGENTS.md", REPO_ROOT / "HANDOFF.md", REPO_ROOT / ".claude-plugin" / "plugin.json"]
    checked = 0
    for f in scan_files:
        if not f.is_file() or f.suffix not in {".md", ".py", ".json", ".sh"} or f.name == "lint_skills.py":
            continue
        checked += 1
        txt = f.read_text(encoding="utf-8", errors="replace")
        m = PRIVATE_PATH_RE.search(txt)
        if m:
            failures.append(f"Private/local path leak in {f.relative_to(REPO_ROOT)}: {m.group(0)}")
    print(f"  [PRIVACY OK] Scanned {checked} portable repo files")

    print("\n=== 4/4: AUTOMATED AUDITOR REGRESSION TEST SUITE ===")
    test_script = SKILLS_ROOT / "bmp-persian" / "scripts" / "test_audit_suite.py"
    res = subprocess.run(["python3", str(test_script)], capture_output=True, text=True)
    if res.returncode != 0:
        failures.append(f"test_audit_suite.py failed:\n{res.stdout}\n{res.stderr}")
    else:
        summary_lines = [ln for ln in (res.stderr + "\n" + res.stdout).splitlines() if ln.strip()]
        for ln in summary_lines[-4:]:
            print(f"  {ln}")

    if failures:
        print("\nSKILL LINT: FAIL")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print("\nSKILL LINT: PASS (0 contradictions, 0 private paths, all budgets/links/scripts/tests green)")


if __name__ == "__main__":
    main()
