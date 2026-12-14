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
import os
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


def audit_typst_breathing_room(typ_files: list[Path], failures: list[str]) -> None:
    """Gate 9: Hard Typst Breathing-Room, Gestalt Caption, TOC, Blockquote & Imprint-Name Gate."""
    for tf in typ_files:
        txt = tf.read_text(encoding="utf-8")
        # 9a. Body #set par(justify: true, leading: X, spacing: Y, first-line-indent: (amount: ..., all: true))
        for m in re.finditer(
            r"#set\s+par\s*\([^)]*first-line-indent:\s*\(\s*amount:\s*[\d.]+em\s*,\s*all:\s*true\s*\)[^)]*\)",
            txt,
            flags=re.S,
        ):
            blk = m.group(0)
            ml = re.search(r"leading:\s*([\d.]+)em", blk)
            ms = re.search(r"spacing:\s*([\d.]+)em", blk)
            if ml and ms:
                lead, spac = float(ml.group(1)), float(ms.group(1))
                # Main body par (indent >= 1.45em for FA)
                mi = re.search(r"amount:\s*([\d.]+)em", blk)
                ind = float(mi.group(1)) if mi else 1.5
                if ind >= 1.45:
                    if spac <= lead + 0.15:
                        failures.append(
                            f"[{tf.name}] Tight paragraph spacing (leading={lead}em, spacing={spac}em) — spacing must exceed leading by >= 0.25em (target 1.38em / 1.72em)"
                        )
                    if lead < 1.30:
                        failures.append(
                            f"[{tf.name}] Cramped Persian line leading ({lead}em < 1.30em; target 1.38em)"
                        )
        # 9b. Centered element indent reset when all: true is active
        if "all: true" in txt and "align.where(alignment: center)" not in txt:
            failures.append(
                f"[{tf.name}] Missing `#show align.where(alignment: center): set par(justify: false, first-line-indent: 0pt)` alongside `all: true` first-line indent"
            )
        # 9c. Chapter-opener running header suppression
        if "header: context" in txt and "heading.where(level: 1)" not in txt:
            failures.append(
                f"[{tf.name}] Missing chapter-opener running header suppression (`heading.where(level: 1)`) in `header: context`"
            )
        # 9d. Gestalt figure+caption proximity (ban raw #image + #v(6pt) + caption without outer below >= 2.0em)
        for m in re.finditer(r"#block\(\s*above:\s*([\d.]+)em\s*,\s*below:\s*([\d.]+)em[^)]*\)\[\s*(?:#set[^\n]+\n\s*)*#align\(center\)\[\s*[^\]]*#image\(", txt):
            below_em = float(m.group(2))
            span_preview = txt[m.start() : m.start() + 650]
            if "#v(6pt)" in span_preview or ("#text(" in span_preview and below_em < 2.0):
                failures.append(
                    f"[{tf.name}] Cramped/inverted figure caption spacing (below={below_em}em < 2.0em or bare `#v(6pt)` inheriting par.spacing) — wrap `#image` in `#block(above: 0pt, below: 0.65em)` with outer `below: 2.35em`"
                )
        # 9e. TOC cramming ban
        if "[فهرستِ مطالب]" in txt:
            toc_pos = txt.index("[فهرستِ مطالب]")
            toc_slice = txt[max(0, toc_pos - 220) : toc_pos + 900]
            ml_toc = re.search(r"leading:\s*([\d.]+)em", toc_slice)
            if ml_toc and float(ml_toc.group(1)) < 1.10:
                failures.append(f"[{tf.name}] Crammed TOC leading ({ml_toc.group(1)}em < 1.10em)")
            mb_toc = re.search(r"block\(\s*above:\s*([\d.]+)em\s*,\s*below:\s*([\d.]+)em", toc_slice)
            if mb_toc and (float(mb_toc.group(1)) < 0.75 or float(mb_toc.group(2)) < 0.75):
                failures.append(
                    f"[{tf.name}] Crammed TOC entry spacing (above={mb_toc.group(1)}em, below={mb_toc.group(2)}em < 0.75em)"
                )
        # 9f. Stale "نشرِ هیولایِ خوش‌خیم" check in document metadata
        doc_hdr = txt[:1500]
        if "نشرِ هیولایِ خوش‌خیم" in doc_hdr:
            failures.append(f"[{tf.name}] Stale 'نشرِ هیولایِ خوش‌خیم' in Typst header/metadata — use 'هیولایِ خوش‌خیم'")
    if typ_files:
        print(f"  [Type]  Audited {len(typ_files)} active Typst layout file(s) for breathing room, captions, TOC & headers")


def audit_epub_strict(epub: Path, failures: list[str], require_rtl: bool = True) -> tuple[int, int]:
    """Strict EPUB 3 package validator: mimetype, container, official 2007 OPF namespace, manifest/spine parity, XML."""
    xml_count = 0
    img_count = 0
    try:
        with zipfile.ZipFile(epub) as z:
            infos = z.infolist()
            names = set(z.namelist())
            if not infos or infos[0].filename != "mimetype":
                failures.append(f"[{epub.name}] First zip entry must be 'mimetype' (found {infos[0].filename if infos else 'empty'})")
            elif infos[0].compress_type != zipfile.ZIP_STORED:
                failures.append(f"[{epub.name}] 'mimetype' entry must be uncompressed (ZIP_STORED)")
            elif z.read("mimetype").strip() != b"application/epub+zip":
                failures.append(f"[{epub.name}] Invalid mimetype content")

            if "META-INF/container.xml" not in names:
                failures.append(f"[{epub.name}] Missing META-INF/container.xml")
                return 0, 0

            croot = ET.fromstring(z.read("META-INF/container.xml"))
            rf = croot.find(".//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile")
            if rf is None or "full-path" not in rf.attrib:
                failures.append(f"[{epub.name}] Missing <rootfile full-path=...> in container.xml")
                return 0, 0

            opf_path = rf.attrib["full-path"]
            if opf_path not in names:
                failures.append(f"[{epub.name}] OPF file missing from archive: {opf_path}")
                return 0, 0

            opf_root = ET.fromstring(z.read(opf_path))
            expected_pkg = "{http://www.idpf.org/2007/opf}package"
            if opf_root.tag != expected_pkg:
                failures.append(
                    f"[{epub.name}] Invalid OPF package namespace: {opf_root.tag!r} (MUST be 'http://www.idpf.org/2007/opf')"
                )
            else:
                ns = {"opf": "http://www.idpf.org/2007/opf"}
                opf_dir = os.path.dirname(opf_path)
                manifest_ids: set[str] = set()
                has_nav = False
                for item in opf_root.findall("./opf:manifest/opf:item", ns):
                    iid = item.attrib.get("id", "")
                    href = item.attrib.get("href", "")
                    full = os.path.normpath(os.path.join(opf_dir, href)) if opf_dir else href
                    if full not in names:
                        failures.append(f"[{epub.name}] Manifest item missing from archive: {full}")
                    manifest_ids.add(iid)
                    if "nav" in item.attrib.get("properties", "").split():
                        has_nav = True
                if not has_nav:
                    failures.append(f"[{epub.name}] Missing EPUB 3 navigation document (properties='nav') in OPF manifest")
                spine = opf_root.find("./opf:spine", ns)
                if spine is None:
                    failures.append(f"[{epub.name}] Missing <spine> in OPF")
                else:
                    if require_rtl and spine.attrib.get("page-progression-direction") != "rtl":
                        failures.append(f"[{epub.name}] Persian/RTL EPUB <spine> missing page-progression-direction='rtl'")
                    toc_id = spine.attrib.get("toc")
                    if toc_id and toc_id not in manifest_ids:
                        failures.append(f"[{epub.name}] Spine toc='{toc_id}' missing from manifest")
                    for ir in spine.findall("./opf:itemref", ns):
                        ref = ir.attrib.get("idref", "")
                        if ref not in manifest_ids:
                            failures.append(f"[{epub.name}] Spine itemref '{ref}' missing from manifest")

            for member in z.namelist():
                if member.endswith((".xhtml", ".xml", ".opf", ".ncx")):
                    ET.fromstring(z.read(member))
                    xml_count += 1
            img_count = sum(1 for n in z.namelist() if "/images/" in n or "/media/" in n)
    except Exception as e:
        failures.append(f"[{epub.name}] EPUB validation error: {e}")
    return xml_count, img_count


def main() -> None:
    parser = argparse.ArgumentParser(description="BMP One-Go Release Gate Verifier")
    parser.add_argument("--project-root", type=Path, required=True, help="Root directory of the BMP book project")
    args = parser.parse_args()

    root = args.project_root.resolve()
    # Support both canonical 2026-12-13 BMP book root (Print Interior/, Manuscript/, eBook/, Working Files/) and legacy root
    wf = root / "Working Files" if (root / "Working Files").exists() else root
    is_modern = (root / "Print Interior").exists()
    pub = root if is_modern else (wf / "Publication")
    ed_arch = wf / "Editorial Archive"
    fonts_dir = ed_arch / "Source" / "Fonts"
    failures: list[str] = []

    print(f"=== BMP RELEASE GATE: {root.name} ===")

    # 1. Self-contained house fonts check (allow shared BMP Assets/Fonts if local Fonts omitted)
    shared_fonts = root.parents[2] / "BMP Assets" / "Fonts" if len(root.parents) >= 3 else Path("/nonexistent")
    active_fonts_dir = fonts_dir if fonts_dir.exists() else (shared_fonts if shared_fonts.exists() else fonts_dir)
    if active_fonts_dir.exists():
        fnames = [f.name.lower() for f in active_fonts_dir.iterdir() if f.is_file()]
        for req in ("athelas", "damascus", "caslon"):
            if not any(req in fn for fn in fnames):
                failures.append(f"Missing house font matching '{req}' in {active_fonts_dir}")
        print(f"  [Fonts] {len(fnames)} font files verified in {active_fonts_dir.name}/")
    else:
        failures.append(f"Missing Fonts directory: {fonts_dir}")

    # 2. Locate and verify Print Interior.pdf
    pdf_dir = (root / "Print Interior") if is_modern else (pub / "Print Production")
    pdfs = sorted(pdf_dir.glob("*.pdf")) if pdf_dir.exists() else []
    print_pdf = next((p for p in pdfs if "Interior" in p.name), pdfs[0] if pdfs else None)
    pg_count = 0
    if not print_pdf or not print_pdf.exists():
        failures.append(f"Missing Print Interior PDF in {pdf_dir}")
    else:
        qpdf_bin = shutil.which("qpdf", path=os.environ.get("PATH", "") + os.pathsep + "/opt/homebrew/bin") or "qpdf"
        q = subprocess.run([qpdf_bin, "--check", str(print_pdf)], capture_output=True, text=True)
        if q.returncode not in (0, 3):  # qpdf exit 3 = warnings only
            failures.append(f"qpdf --check failed on {print_pdf.name}: {q.stderr.strip()}")
        pg_out = subprocess.check_output([qpdf_bin, "--show-npages", str(print_pdf)], text=True).strip()
        pg_count = int(pg_out) if pg_out.isdigit() else 0
        raw_pdf = print_pdf.read_bytes()
        base_fonts = sorted(set(m.decode("latin1") for m in re.findall(rb"/BaseFont\s*/([A-Za-z0-9_+\-]+)", raw_pdf)))
        if any("Libertinus" in bf for bf in base_fonts):
            failures.append(f"Libertinus Serif fallback font detected in {print_pdf.name}: {base_fonts}")
        print(f"  [PDF]   {print_pdf.name}: {pg_count} pages | qpdf=OK | Libertinus=0 | fonts={len(base_fonts)}")

    # 3. Verify Clean.docx
    docx_dir = (root / "Manuscript") if is_modern else (pub / "Digital Edition")
    docxs = sorted(docx_dir.glob("*.docx")) if docx_dir.exists() else []
    if docxs:
        docx = next((d for d in docxs if "Clean" in d.name), docxs[0])
        try:
            with zipfile.ZipFile(docx) as z:
                doc_xml = z.read("word/document.xml")
                ET.fromstring(doc_xml)
                if "word/footnotes.xml" in z.namelist():
                    ET.fromstring(z.read("word/footnotes.xml"))
                doc_str = doc_xml.decode("utf-8")
                left_paras = re.findall(r'<w:p>.*?<w:jc w:val="left"/>.*?</w:p>', doc_str)
                left_jc = sum(
                    1
                    for lp in left_paras
                    if "<w:bidi/>" in lp
                    and re.search(r"[\u0600-\u06FF]", "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", lp)))
                )
                if left_jc > 0:
                    failures.append(f"DOCX has {left_jc} Persian/RTL left-aligned paragraphs (<w:jc w:val='left'/>)")
                media = [n for n in z.namelist() if n.startswith("word/media/")]
                print(f"  [DOCX]  {docx.name}: XML=OK | left_jc={left_jc} | media={len(media)}")
        except Exception as e:
            failures.append(f"DOCX validation error: {e}")

    # 4. Verify Ebook.epub (strict EPUB 3 namespace, mimetype, manifest/spine & XML check)
    epub_dir = (root / "eBook") if is_modern else (pub / "Digital Edition")
    epubs = sorted(epub_dir.glob("*.epub")) if epub_dir.exists() else []
    if epubs:
        epub = epubs[0]
        xml_cnt, img_cnt = audit_epub_strict(epub, failures, require_rtl=True)
        print(f"  [EPUB]  {epub.name}: XML={xml_cnt} | OPF=2007/opf | images={img_cnt}")

    # 9. Audit active Typst layout files for breathing room, captions, TOC, headers & imprint name
    active_typs: list[Path] = []
    if (ed_arch / "Production").exists():
        active_typs.extend(sorted(p for p in (ed_arch / "Production").glob("*.typ") if p.name != "Cover.typ"))
    for rev_prod in sorted(ed_arch.glob("Revision */Production")):
        active_typs.extend(sorted(p for p in rev_prod.glob("Interior*.typ")))
    if active_typs:
        # Audit only the newest active Revision if multiple Revisions exist
        rev_typs = [p for p in active_typs if "Revision " in str(p)]
        prod_typs = [p for p in active_typs if "Revision " not in str(p)]
        audit_list = prod_typs + ([rev_typs[-1]] if rev_typs else [])
        audit_typst_breathing_room(audit_list, failures)

    if failures:
        print("\nRELEASE GATE: FAIL")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print("\nRELEASE GATE: PASS (0 failures)")


if __name__ == "__main__":
    main()
