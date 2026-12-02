#!/usr/bin/env python3
"""Deterministic anti-slop UI scanner across web, SwiftUI, and Compose files.

Zero external dependencies. Catches high-confidence AI-generated UI slop,
accessibility bans, and mobile-web pitfalls before shipping.

Usage:
  python3 scan_ui_slop.py <path> [--strict]
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "dist",
    "build",
    "out",
    ".build",
    "DerivedData",
    "Pods",
    ".gradle",
    "__pycache__",
    ".venv",
    "venv",
}

UI_EXTENSIONS = {
    ".html",
    ".htm",
    ".css",
    ".scss",
    ".jsx",
    ".tsx",
    ".vue",
    ".svelte",
    ".swift",
    ".kt",
}

WEB_EXTENSIONS = {".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte"}


@dataclass
class Finding:
    severity: str  # BAN | WARN | INFO
    file: str
    line: int
    rule: str
    message: str


RULES: list[tuple[str, str, re.Pattern[str], set[str], str]] = [
    (
        "BAN",
        "no-purple-blue-gradient",
        re.compile(
            r"(from-(?:purple|indigo|violet)-\d+[^\"'\n]*(?:to-(?:blue|cyan|indigo|purple)-|via-(?:purple|indigo|blue)-))"
            r"|(#667eea.*#764ba2|#764ba2.*#667eea)",
            re.IGNORECASE,
        ),
        UI_EXTENSIONS,
        "Purple/indigo-to-blue gradient trope detected; derive palette from the product's world instead.",
    ),
    (
        "BAN",
        "no-disable-zoom",
        re.compile(r"(user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b)", re.IGNORECASE),
        {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"},
        "Disabling pinch-zoom is an accessibility failure; set input font-size >= 16px instead.",
    ),
    (
        "BAN",
        "no-gradient-text",
        re.compile(r"bg-clip-text\s+text-transparent|(-webkit-background-clip:\s*text)", re.IGNORECASE),
        WEB_EXTENSIONS,
        "Gradient text is an AI-slop tell; use weight, scale, and contrast for emphasis.",
    ),
    (
        "WARN",
        "no-eyebrow-kicker",
        re.compile(
            r"(class(?:Name)?\s*=\s*[\"'][^\"']*\b(?:eyebrow|kicker)\b)|"
            r"(uppercase\s+tracking-(?:wider|widest)\s+text-(?:xs|\[1[01]px\]))",
            re.IGNORECASE,
        ),
        WEB_EXTENSIONS,
        "Eyebrow/kicker label above heading detected; let the heading carry its own weight.",
    ),
    (
        "WARN",
        "no-transition-all",
        re.compile(r"\btransition:\s*all\b|\btransition-all\b", re.IGNORECASE),
        WEB_EXTENSIONS,
        "Avoid `transition: all`; animate only transform, opacity, or clip-path.",
    ),
    (
        "WARN",
        "no-100vh-mobile",
        re.compile(r"(?:height|min-height)\s*:\s*100vh\b|\bh-screen\b|\bmin-h-screen\b"),
        WEB_EXTENSIONS,
        "Use `100dvh`/`100svh` (or `h-dvh`/`min-h-dvh`) instead of `100vh` so mobile URL bars do not clip UI.",
    ),
    (
        "WARN",
        "no-emoji-ui-icon",
        re.compile(
            r"(?:<button[^>]*>|<h[1-3][^>]*>|Label\s*\(|Button\s*\()[^<\n]{0,40}[\U0001F300-\U0001FAFF\u2600-\u27BF]",
        ),
        UI_EXTENSIONS,
        "Unicode emoji used inside a button/heading/label; use a consistent single-weight icon system.",
    ),
    (
        "WARN",
        "no-raw-outline-none",
        re.compile(r"\boutline:\s*none\b|\boutline:\s*0\b|\boutline-none\b"),
        WEB_EXTENSIONS,
        "Removing focus outline without a styled `:focus-visible` ring harms keyboard accessibility.",
    ),
]


def scan_file(path: Path, root: Path) -> list[Finding]:
    """Scan a single UI source file against deterministic anti-slop rules."""
    findings: list[Finding] = []
    ext = path.suffix.lower()
    rel = str(path.relative_to(root)) if path != root else path.name
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return findings

    for idx, line_text in enumerate(lines, start=1):
        for severity, rule, pattern, exts, msg in RULES:
            if ext in exts and pattern.search(line_text):
                findings.append(Finding(severity, rel, idx, rule, msg))
    return findings


def scan_target(target: Path) -> tuple[list[Finding], int]:
    """Walk target path and collect findings across all UI files."""
    findings: list[Finding] = []
    scanned = 0

    if target.is_file():
        return scan_file(target, target.parent), 1

    if not (target / "DESIGN.md").is_file() and not (target / "docs" / "DESIGN.md").is_file():
        findings.append(
            Finding("INFO", ".", 0, "missing-design-md", "No DESIGN.md found at project root or docs/DESIGN.md.")
        )
    if not (target / "PRODUCT.md").is_file() and not (target / "docs" / "PRODUCT.md").is_file():
        findings.append(
            Finding("INFO", ".", 0, "missing-product-md", "No PRODUCT.md found at project root or docs/PRODUCT.md.")
        )

    for path in sorted(target.rglob("*")):
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in UI_EXTENSIONS:
            scanned += 1
            findings.extend(scan_file(path, target))

    return findings, scanned


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic anti-slop UI scanner.")
    parser.add_argument("path", help="Project directory or UI file to scan.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any BAN findings are detected.")
    args = parser.parse_args()

    target = Path(args.path).expanduser().resolve()
    if not target.exists():
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        return 2

    findings, scanned = scan_target(target)
    bans = [f for f in findings if f.severity == "BAN"]
    warns = [f for f in findings if f.severity == "WARN"]
    infos = [f for f in findings if f.severity == "INFO"]

    print(f"Anti-Slop UI Scan: {target} ({scanned} UI files scanned)")
    print(f"Summary: {len(bans)} BAN, {len(warns)} WARN, {len(infos)} INFO")
    for f in findings:
        loc = f"{f.file}:{f.line}" if f.line else f.file
        print(f"[{f.severity}] {loc} ({f.rule}): {f.message}")

    if args.strict and bans:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
