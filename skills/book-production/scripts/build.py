#!/usr/bin/env python3
"""
Build a print-ready PDF and a reflowable EPUB from a Markdown manuscript.

Part of the book-production skill. This script NEVER modifies the manuscript.
It only reads the editable Markdown sources and meta.typ config, and writes
generated artifacts under build/ (safe to delete and regenerate).

Project layout (relative to the project directory):

    manuscript/front.md   — front matter prose (dedication, preface, …)
    manuscript/body.md    — the book body (chapters)        [required]
    manuscript/back.md    — back matter (appendices, notes, …)
    meta.typ              — editable typesetting + metadata config
    epub/style.css        — optional EPUB stylesheet (bundled fallback used otherwise)

    build/                — generated (do not hand-edit)
        book.pdf          — print-ready PDF
        book.epub         — reflowable EPUB

Usage:

    python3 build.py [--project DIR] [--skip-pdf] [--skip-epub]

Requirements (on PATH): `typst` (>= 0.15) and `pandoc` (>= 3.2, for the Typst writer).
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_ROOT / "assets" / "typst" / "book.typ"
FALLBACK_CSS = SKILL_ROOT / "assets" / "epub" / "style.css"

# Book metadata keys shared by meta.typ and EPUB metadata.
META_KEYS = {
    "book-title": "title",
    "book-subtitle": "subtitle",
    "book-author": "author",
    "book-publisher": "publisher",
    "book-year": "date",
    "book-isbn": "isbn",
    "book-lang": "lang",
    "book-dir": "dir",
}


def find_tool(name: str) -> str | None:
    """Return the executable path for a tool, or None if not on PATH."""
    return shutil.which(name)


def require_tool(name: str) -> str:
    path = find_tool(name)
    if path is None:
        sys.exit(f"error: required tool '{name}' not found on PATH")
    return path


def read_meta(meta_typ: Path) -> dict[str, str]:
    """Extract book-title, book-author, … string bindings from meta.typ."""
    text = meta_typ.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for key in META_KEYS:
        m = re.search(rf'#let\s+{re.escape(key)}\s*=\s*"([^"]*)"', text)
        if m:
            out[key] = m.group(1)
    return out


def locate_manuscript(project: Path) -> dict[str, Path]:
    """Locate front/body/back Markdown sources.

    Checks manuscript/ first, then the project root.
    """
    found: dict[str, Path] = {}
    for name in ("front", "body", "back"):
        cand = project / "manuscript" / f"{name}.md"
        if not cand.exists():
            cand = project / f"{name}.md"
        if cand.exists():
            found[name] = cand
    return found


def run(cmd: list[str], cwd: Path) -> None:
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        sys.exit(f"error: command failed (exit {result.returncode}): {' '.join(cmd)}")


def build_pdf(project: Path, build_dir: Path, manuscripts: dict[str, Path]) -> None:
    pandoc = require_tool("pandoc")
    typst = require_tool("typst")

    meta_typ = project / "meta.typ"
    if not meta_typ.exists():
        sys.exit("error: meta.typ not found in project directory")

    build_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy the editable config into the build directory.
    shutil.copyfile(meta_typ, build_dir / "meta.typ")
    print("copied meta.typ -> build/meta.typ")

    # 2. Convert each manuscript fragment to a Typst fragment (empty stub if omitted).
    for name in ("front", "body", "back"):
        dst = build_dir / f"{name}.typ"
        if name not in manuscripts:
            dst.write_text("", encoding="utf-8")
            continue
        src = manuscripts[name]
        run(
            [
                pandoc,
                str(src),
                "-f", "markdown+smart",
                "-t", "typst",
                "--wrap=none",
                "-o", str(dst),
            ],
            cwd=project,
        )
        print(f"converted {src.name} -> build/{name}.typ")

    # 3. Copy the print template and compile.
    shutil.copyfile(TEMPLATE, build_dir / "book.typ")
    typst_cmd = [typst, "compile"]
    fonts_dir = project / "fonts"
    if fonts_dir.is_dir():
        typst_cmd += ["--font-path", str(fonts_dir)]
    typst_cmd += ["book.typ", "book.pdf"]
    run(typst_cmd, cwd=build_dir)
    print("built build/book.pdf")


def set_epub_rtl_progression(epub_path: Path) -> None:
    """Ensure OPF spine carries page-progression-direction='rtl' and XHTML carries dir='rtl'."""
    import zipfile

    tmp_path = epub_path.with_suffix(".tmp.epub")
    with zipfile.ZipFile(epub_path, "r") as zin, zipfile.ZipFile(tmp_path, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith(".opf"):
                text = data.decode("utf-8")
                if "page-progression-direction=" not in text:
                    text = re.sub(
                        r"<spine\b([^>]*)>",
                        r'<spine\1 page-progression-direction="rtl">',
                        text,
                        count=1,
                    )
                data = text.encode("utf-8")
            elif item.filename.endswith(".xhtml"):
                text = data.decode("utf-8")
                if 'dir="rtl"' not in text:
                    text = re.sub(
                        r"<html\b([^>]*)>",
                        r'<html\1 dir="rtl">',
                        text,
                        count=1,
                    )
                data = text.encode("utf-8")
            compress = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(item, data, compress_type=compress)
    tmp_path.replace(epub_path)


def build_epub(project: Path, build_dir: Path, manuscripts: dict[str, Path]) -> None:
    pandoc = require_tool("pandoc")

    # Front matter first, body, then back matter, in a single EPUB.
    ordered = [manuscripts[name] for name in ("front", "body", "back") if name in manuscripts]
    if not ordered:
        sys.exit("error: no manuscript files found; nothing to convert to EPUB")

    build_dir.mkdir(parents=True, exist_ok=True)
    meta = read_meta(project / "meta.typ")
    book_lang = meta.get("book-lang", "en") or "en"
    book_dir = meta.get("book-dir", "ltr") or "ltr"

    css = project / "epub" / "style.css"
    if not css.exists():
        css = FALLBACK_CSS

    epub_out = build_dir / "book.epub"
    cmd = [
        pandoc,
        *[str(p) for p in ordered],
        "-f", "markdown+smart",
        "-t", "epub3",
        "--toc",
        "--toc-depth=2",
        "--css", str(css),
        "--metadata", f"title={meta.get('book-title', 'Untitled')}",
        "--metadata", f"author={meta.get('book-author', '')}",
        "--metadata", f"publisher={meta.get('book-publisher', '')}",
        "--metadata", f"lang={book_lang}",
        "--metadata", f"dir={book_dir}",
        "-o", str(epub_out),
    ]
    if meta.get("book-subtitle"):
        cmd += ["--metadata", f"subtitle={meta['book-subtitle']}"]
    if meta.get("book-year"):
        cmd += ["--metadata", f"date={meta['book-year']}"]

    run(cmd, cwd=project)
    if book_dir == "rtl":
        set_epub_rtl_progression(epub_out)
    print("built build/book.epub")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build print PDF + EPUB from a Markdown manuscript.")
    parser.add_argument("--project", default=".", help="project directory (default: cwd)")
    parser.add_argument("--skip-pdf", action="store_true", help="skip the print PDF build")
    parser.add_argument("--skip-epub", action="store_true", help="skip the EPUB build")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    build_dir = project / "build"

    manuscripts = locate_manuscript(project)
    if "body" not in manuscripts:
        sys.exit("error: no body manuscript found (manuscript/body.md or body.md)")

    print(f"Project: {project}")
    print(f"Found manuscript files: {', '.join(sorted(manuscripts))}")

    if not args.skip_pdf:
        print("\n== Building print PDF ==")
        build_pdf(project, build_dir, manuscripts)

    if not args.skip_epub:
        print("\n== Building EPUB ==")
        build_epub(project, build_dir, manuscripts)

    print("\nDone. Outputs in build/")


if __name__ == "__main__":
    main()
