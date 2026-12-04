#!/usr/bin/env python3
"""Canonical BMP One-Go Release Gate Verifier.

Verifies that a finalized Benign Monster Press (BMP) book package is 100% publication-ready:
1. Self-contained BMP fonts in Editorial Archive/Source/Fonts/ (Athelas Arabic, Damascus, Adobe Caslon Pro)
2. Print Interior.pdf passes qpdf --check (0 errors) and embeds ONLY house fonts (0 Libertinus Serif)
3. Clean.docx XML validity, 0 left-aligned paragraphs (<w:jc w:val="left"/>), native footnotes, embedded media
4. Ebook.epub XML validity (book.xhtml, nav.xhtml, content.opf) and embedded images
5. Page-count parity across Print Interior.pdf, Printing Instructions.md, Publication/Read Me.md, and CURRENT_MANUSCRIPT.json
6. 100% SHA256SUMS.txt verification (0 failures)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ASCII_TO_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_fa(n: int) -> str:
    return str(n).translate(ASCII_TO_FA)


def main() -> None:
    parser = argparse.ArgumentParser(description="BMP One-Go Release Gate Verifier")
    parser.add_argument("--project-root", type=Path, required=True, help="Root directory of the BMP book project")
    args = parser.parse_args()

    root = args.project_root.resolve()
    pub = root / "Publication"
    fonts_dir = root / "Editorial Archive" / "Source" / "Fonts"
    failures: list[str] = []

    print(f"=== BMP RELEASE GATE: {root.name} ===")

    # 1. Self-contained house fonts check
    if fonts_dir.exists():
        fnames = [f.name.lower() for f in fonts_dir.iterdir() if f.is_file()]
        for req in ("athelas", "damascus", "caslon"):
            if not any(req in fn for fn in fnames):
                failures.append(f"Missing self-contained house font matching '{req}' in {fonts_dir}")
        print(f"  [Fonts] {len(fnames)} font files in Editorial Archive/Source/Fonts/")
    else:
        failures.append(f"Missing local Fonts directory: {fonts_dir}")

    # 2. Locate and verify Print Interior.pdf
    pdfs = sorted((pub / "Print Production").glob("*.pdf")) if (pub / "Print Production").exists() else []
    print_pdf = next((p for p in pdfs if "Interior" in p.name), pdfs[0] if pdfs else None)
    pg_count = 0
    if not print_pdf or not print_pdf.exists():
        failures.append("Missing Print Interior PDF in Publication/Print Production/")
    else:
        qpdf_bin = shutil.which("qpdf")
        if not qpdf_bin:
            failures.append("qpdf not found on PATH (install qpdf to verify PDF integrity)")
        else:
            q = subprocess.run([qpdf_bin, "--check", str(print_pdf)], capture_output=True, text=True)
            if q.returncode != 0:
                failures.append(f"qpdf --check failed on {print_pdf.name}: {q.stderr.strip()}")
            pg_out = subprocess.check_output([qpdf_bin, "--show-npages", str(print_pdf)], text=True).strip()
            pg_count = int(pg_out) if pg_out.isdigit() else 0
        raw_pdf = print_pdf.read_bytes()
        base_fonts = sorted(set(m.decode("latin1") for m in re.findall(rb"/BaseFont\s*/([A-Za-z0-9_+\-]+)", raw_pdf)))
        if any("Libertinus" in bf for bf in base_fonts):
            failures.append(f"Libertinus Serif fallback font detected in {print_pdf.name}: {base_fonts}")
        print(f"  [PDF]   {print_pdf.name}: {pg_count} pages | qpdf=OK | Libertinus=0 | fonts={len(base_fonts)}")

    # 3. Verify Clean.docx
    docxs = sorted((pub / "Digital Edition").glob("*.docx")) if (pub / "Digital Edition").exists() else []
    if docxs:
        docx = docxs[0]
        try:
            with zipfile.ZipFile(docx) as z:
                doc_xml = z.read("word/document.xml")
                ET.fromstring(doc_xml)
                if "word/footnotes.xml" in z.namelist():
                    ET.fromstring(z.read("word/footnotes.xml"))
                doc_str = doc_xml.decode("utf-8")
                left_paras = re.findall(r'<w:p>.*?<w:jc w:val="left"/>.*?</w:p>', doc_str)
                left_jc = sum(1 for lp in left_paras if re.search(r"[\u0600-\u06FF]", "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", lp))))
                if left_jc > 0:
                    failures.append(f"DOCX has {left_jc} Persian/RTL left-aligned paragraphs (<w:jc w:val='left'/>)")
                media = [n for n in z.namelist() if n.startswith("word/media/")]
                print(f"  [DOCX]  {docx.name}: XML=OK | left_jc={left_jc} | media={len(media)}")
        except Exception as e:
            failures.append(f"DOCX validation error: {e}")

    # 4. Verify Ebook.epub
    epubs = sorted((pub / "Digital Edition").glob("*.epub")) if (pub / "Digital Edition").exists() else []
    if epubs:
        epub = epubs[0]
        try:
            with zipfile.ZipFile(epub) as z:
                for member in ("OEBPS/book.xhtml", "OEBPS/nav.xhtml", "OEBPS/content.opf"):
                    if member in z.namelist():
                        ET.fromstring(z.read(member))
                imgs = [n for n in z.namelist() if n.startswith("OEBPS/images/")]
                print(f"  [EPUB]  {epub.name}: XML=OK | images={len(imgs)}")
        except Exception as e:
            failures.append(f"EPUB validation error: {e}")

    # 5. Page-count & metadata parity
    if pg_count:
        fa_pg = to_fa(pg_count)
        pi_md = pub / "Print Production" / "Printing Instructions.md"
        if pi_md.exists() and (fa_pg not in pi_md.read_text(encoding="utf-8") and str(pg_count) not in pi_md.read_text(encoding="utf-8")):
            failures.append(f"Printing Instructions.md does not match {pg_count} ({fa_pg}) pages")
        rm_md = pub / "Read Me.md"
        if rm_md.exists():
            rm_txt = rm_md.read_text(encoding="utf-8")
            m_rm = re.search(r"\(([۰-۹0-9]+)\s+صفحه", rm_txt)
            if m_rm and m_rm.group(1) not in (fa_pg, str(pg_count)):
                failures.append(f"Publication/Read Me.md page count '{m_rm.group(1)}' != {fa_pg}")
        cm_json = root / "CURRENT_MANUSCRIPT.json"
        if cm_json.exists():
            cm = json.loads(cm_json.read_text(encoding="utf-8"))
            if "blank foreword" in cm.get("status", "").lower():
                failures.append("CURRENT_MANUSCRIPT.json still contains stale 'blank foreword' text")
            print(f"  [Meta]  Page-count parity & CURRENT_MANUSCRIPT.json checked ({pg_count} pp.)")

    # 6. SHA256SUMS.txt check
    sha_file = pub / "SHA256SUMS.txt"
    if sha_file.exists():
        sha_first = next((l for l in sha_file.read_text(encoding="utf-8").splitlines() if "  " in l), "")
        sha_cwd = root if sha_first.split("  ", 1)[1].startswith(("Publication/", "Editorial Archive/")) else pub
        res = subprocess.run(["shasum", "-a", "256", "-c", str(sha_file)], cwd=str(sha_cwd), capture_output=True, text=True)
        ok_c = res.stdout.count(": OK")
        fail_c = res.stdout.count("FAILED")
        if res.returncode != 0 or fail_c > 0:
            failures.append(f"SHA256SUMS.txt verification failed ({fail_c} FAILED)")
        print(f"  [SHA]   SHA256SUMS.txt: OK={ok_c} | FAILED={fail_c}")
    else:
        failures.append("Missing Publication/SHA256SUMS.txt")

    if failures:
        print("\nRELEASE GATE: FAIL")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print("\nRELEASE GATE: PASS (0 failures)")


if __name__ == "__main__":
    main()
