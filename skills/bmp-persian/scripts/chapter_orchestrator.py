#!/usr/bin/env python3
"""Deterministic Chapter Orchestrator & Selective-Freeze State Machine for BMP Books.

Moves book workflow state, chapter style-exemplar + glossary slicing, and
SHA-256 selective-freeze protection out of the LLM's fallible memory into
verified local JSON state (`Editorial Archive/Production/freeze_manifest.json`).

Subcommands:
  init-book      Scaffold canonical BMP folders, book_profile.json & freeze_manifest.json
  prepare-slice  Build a lean Phase 2 drafting brief (chapter-matched exemplars + glossary + freeze guard)
  gate           Verify freeze integrity + run run_all_gates.py --draft-only & record status
  record-review  Record SHA-256-bound Two-Brain review sign-off (blind-critic / bilingual-verify)
  verify-reviews Fail if any prose chapter lacks up-to-date blind-critic + bilingual-verify sign-off
  freeze         SHA-256 lock verified blocks/chapters after audit_persian check + snapshot
  verify-freeze  Fail immediately if any frozen [BLOCK_ID] was modified or deleted
  unfreeze       Deliberately unlock specific blocks with an audit-log reason
  compress-pdf   Create a crisp mobile/WhatsApp PDF (100% vector text untouched, large photos JPEG-compressed)
  status         Print an instant book-wide production dashboard for any agent/human
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPTS_DIR.parent
BLOCK_HEADER_RE = re.compile(r"^\s*\[([A-Za-z0-9_.-]+)\]\s*(.*)$")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, str(path))
    if not spec or not spec.loader:
        raise RuntimeError(f"Unable to load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_audit_persian() -> Any:
    for p in (
        SKILL_ROOT.parent / "natural-persian-prose" / "scripts" / "audit_persian.py",
    ):
        if p.is_file():
            return load_module("audit_persian", p)
    return None


def parse_blocks(text: str) -> dict[str, str]:
    blocks: dict[str, list[str]] = {}
    cur_id: str | None = None
    for line in text.splitlines():
        m = BLOCK_HEADER_RE.match(line)
        if m:
            cur_id = m.group(1)
            blocks[cur_id] = [m.group(2)] if m.group(2).strip() else []
        elif cur_id is not None:
            if line.strip() or blocks[cur_id]:
                blocks[cur_id].append(line)
    return {bid: "\n".join(lines).strip() for bid, lines in blocks.items() if "\n".join(lines).strip()}


def hash_block(text: str) -> str:
    normalized = "\n".join(ln.rstrip() for ln in text.strip().splitlines())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def manifest_path(root: Path) -> Path:
    return root / "Editorial Archive" / "Production" / "freeze_manifest.json"


def profile_path(root: Path) -> Path:
    return root / "Editorial Archive" / "Production" / "book_profile.json"


def load_manifest(root: Path) -> dict[str, Any]:
    mp = manifest_path(root)
    if mp.is_file():
        return json.loads(mp.read_text(encoding="utf-8"))
    return {
        "schema_version": 1,
        "book_title": root.name,
        "updated_at": utc_now(),
        "chapters": {},
        "history": [],
    }


def save_manifest(root: Path, data: dict[str, Any]) -> None:
    mp = manifest_path(root)
    mp.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = utc_now()
    mp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_glossary_terms(glossary_file: Path) -> list[tuple[str, str]]:
    """Extract (english_term, full_entry_line) pairs from Master Glossary.md."""
    if not glossary_file.is_file():
        return []
    terms: list[tuple[str, str]] = []
    for raw in glossary_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or set(line) <= set("|-: "):
            continue
        # Markdown table row: | English Term | Persian Term | Notes |
        if line.startswith("|") and line.count("|") >= 3:
            cells = [c.strip().strip("*`") for c in line.strip("|").split("|")]
            if len(cells) >= 2 and cells[0] and cells[0].lower() not in {"english", "source", "term", "original"}:
                terms.append((cells[0], f"{cells[0]} -> {cells[1]}" + (f" ({cells[2]})" if len(cells) > 2 and cells[2] else "")))
            continue
        # Bullet entry: - **English Term**: Persian Term
        m = re.match(r"^[-*]\s+\*\*([^*]{2,60})\*\*\s*[:—–-]\s*(.+)$", line)
        if m:
            terms.append((m.group(1).strip(), f"{m.group(1).strip()} -> {m.group(2).strip()}"))
    return terms


def match_glossary_for_text(en_text: str, terms: list[tuple[str, str]]) -> list[str]:
    low = en_text.lower()
    matched: list[str] = []
    seen: set[str] = set()
    for term, rendered in terms:
        tlow = term.lower()
        if len(tlow) < 3 or tlow in seen:
            continue
        if re.search(rf"\b{re.escape(tlow)}\b", low):
            matched.append(rendered)
            seen.add(tlow)
    return matched


def find_chapter_file(root: Path, chapter: str, suffix: str) -> Path:
    drafts = root / "Editorial Archive" / "Chapter Drafts"
    direct = drafts / f"{chapter}_{suffix}.md"
    if direct.is_file():
        return direct
    for cand in sorted(drafts.glob(f"*{chapter}*_{suffix}.md")):
        return cand
    return direct


def cmd_init_book(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    dirs = [
        root / "Editorial Archive" / "Source" / "Fonts",
        root / "Editorial Archive" / "Chapter Drafts",
        root / "Editorial Archive" / "Introduction and Notes",
        root / "Editorial Archive" / "Production" / "Briefs",
        root / "Editorial Archive" / "QA",
        root / "Editorial Archive" / "Snapshots",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    pp = profile_path(root)
    if not pp.exists() or args.overwrite_profile:
        profile = {
            "book_title": args.title,
            "author": args.author,
            "primary_pole": args.pole,
            "calendar_policy": args.calendar,
            "preserve_imperial_units": True,
            "locked_zwnj": ["اینجا", "آنجا", "بی‌آنکه", "همه‌چیز", "هیچ‌چیز", "به‌شدّت"],
            "banned_calques": [],
            "terminology_locks": {},
            "contextual_transliteration_table": {
                "transliterate": {},
                "translate": {},
                "transcreate": {},
                "strip_foreign_gloss": [],
            },
            "phonetic_opacity_policy": "phonetic_with_footnote",
            "created_at": utc_now(),
        }
        pp.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    mp = manifest_path(root)
    if not mp.exists():
        manifest = {
            "schema_version": 1,
            "book_title": args.title,
            "author": args.author,
            "primary_pole": args.pole,
            "updated_at": utc_now(),
            "chapters": {},
            "history": [{"at": utc_now(), "action": "init-book", "detail": f"Initialized {args.title} ({args.pole})"}],
        }
        save_manifest(root, manifest)

    gl = root / "Editorial Archive" / "Introduction and Notes" / "Master Glossary.md"
    if not gl.exists():
        gl.write_text(
            f"# Master Glossary — {args.title}\n\n"
            "| English | Locked Persian | Notes |\n"
            "| :--- | :--- | :--- |\n",
            encoding="utf-8",
        )

    print(f"Initialized BMP book workspace at {root}")
    print(f"  - Profile:  {pp}")
    print(f"  - Manifest: {mp}")
    print(f"  - Glossary: {gl}")
    return 0


def cmd_prepare_slice(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    en_path = args.source.resolve() if args.source else find_chapter_file(root, args.chapter, "English")
    if not en_path.is_file():
        print(f"ERROR: English chapter source not found: {en_path}", file=sys.stderr)
        return 1

    en_text = en_path.read_text(encoding="utf-8")
    en_blocks = parse_blocks(en_text)

    pole = args.pole
    pp = profile_path(root)
    profile: dict[str, Any] = {}
    if pp.is_file():
        profile = json.loads(pp.read_text(encoding="utf-8"))
        if pole == "auto":
            pole = profile.get("primary_pole", "auto")

    # Retrieve top-K targeted style exemplars using retrieve_exemplars.py
    ret_mod = load_module("retrieve_exemplars", SCRIPTS_DIR / "retrieve_exemplars.py")
    banks = [ret_mod.DEFAULT_BANK]
    local_bank = root / "Editorial Archive" / "Production" / "exemplars_local.jsonl"
    if local_bank.is_file():
        banks.append(local_bank)
    for eb in (args.extra_bank or []):
        banks.append(eb)
    bank = ret_mod.load_bank(banks)
    features, selected = ret_mod.retrieve_top_k(en_text, bank, pole=pole, k=args.k)
    exemplars_md = ret_mod.format_markdown_brief(features, selected, pole=pole)

    # Extract only glossary terms relevant to this chapter
    gl_path = root / "Editorial Archive" / "Introduction and Notes" / "Master Glossary.md"
    matched_terms = match_glossary_for_text(en_text, parse_glossary_terms(gl_path))

    # Check frozen blocks guard
    manifest = load_manifest(root)
    ch_entry = manifest.setdefault("chapters", {}).setdefault(
        args.chapter,
        {"status": "pending", "en_blocks": len(en_blocks), "frozen_blocks": {}, "last_gate_pass": None},
    )
    ch_entry["en_blocks"] = len(en_blocks)
    frozen_ids = sorted(ch_entry.get("frozen_blocks", {}).keys())

    brief_lines = [
        f"# Phase 2 Drafting Brief — {args.chapter}",
        f"- **Source File:** `{en_path.name}` (`{len(en_blocks)}` blocks)",
        f"- **Book Pole:** `{pole}` | **Calendar:** `{profile.get('calendar_policy', 'gregorian')}` | **Imperial Units:** `preserve` | **Phonetic Opacity:** `{profile.get('phonetic_opacity_policy', 'phonetic_with_footnote')}`",
        "",
        "## Locked Glossary Terms Appearing in This Chapter",
    ]
    if matched_terms:
        for t in matched_terms:
            brief_lines.append(f"- {t}")
    else:
        brief_lines.append("- *(No Master Glossary terms matched in this chapter; log any new recurring names/terms before finishing.)*")

    ct_table = profile.get("contextual_transliteration_table") or {}
    if isinstance(ct_table, dict) and any(ct_table.get(k) for k in ("transliterate", "translate", "transcreate", "strip_foreign_gloss")):
        brief_lines.extend(["", "## Contextual Transliteration & Slang Locks"])
        for bucket in ("transliterate", "translate", "transcreate"):
            items = ct_table.get(bucket) or {}
            if isinstance(items, dict) and items:
                pairs = ", ".join(f"`{k}` → `{v}`" for k, v in items.items())
                brief_lines.append(f"- **{bucket.title()}:** {pairs}")
        strips = ct_table.get("strip_foreign_gloss") or []
        if strips:
            brief_lines.append(f"- **Strip Foreign-Reader Glosses:** {', '.join(f'`{s}`' for s in strips)}")

    if frozen_ids:
        brief_lines.extend([
            "",
            "## DO NOT MODIFY — Already Frozen Blocks",
            f"The following `{len(frozen_ids)}` block(s) are SHA-256 locked in `freeze_manifest.json`. Leave them byte-identical unless explicitly unfrozen:",
            ", ".join(f"`{bid}`" for bid in frozen_ids),
        ])

    brief_lines.extend(["", exemplars_md])

    brief_path = root / "Editorial Archive" / "Production" / "Briefs" / f"{args.chapter}_brief.md"
    brief_path.parent.mkdir(parents=True, exist_ok=True)
    brief_path.write_text("\n".join(brief_lines).rstrip() + "\n", encoding="utf-8")
    save_manifest(root, manifest)

    print(f"Prepared Phase 2 brief -> {brief_path}")
    print(f"  - Blocks: {len(en_blocks)} | Matched Glossary Terms: {len(matched_terms)} | Exemplars: {len(selected)} | Frozen Guard: {len(frozen_ids)}")
    return 0


def verify_freeze_internal(root: Path, chapter_filter: str | None = None) -> tuple[bool, list[str], int]:
    manifest = load_manifest(root)
    violations: list[str] = []
    checked = 0

    for ch_name, ch_data in sorted(manifest.get("chapters", {}).items()):
        if chapter_filter and ch_name != chapter_filter:
            continue
        frozen_map: dict[str, dict[str, Any]] = ch_data.get("frozen_blocks", {})
        if not frozen_map:
            continue
        fa_path = find_chapter_file(root, ch_name, "Persian")
        if not fa_path.is_file():
            violations.append(f"{ch_name}: MISSING_FILE ({fa_path.name}) — {len(frozen_map)} frozen block(s) vanished!")
            continue
        cur_blocks = parse_blocks(fa_path.read_text(encoding="utf-8"))
        for bid, meta in sorted(frozen_map.items()):
            checked += 1
            if bid not in cur_blocks:
                violations.append(f"{ch_name} [{bid}]: DELETED (was frozen at {meta.get('frozen_at')})")
                continue
            cur_hash = hash_block(cur_blocks[bid])
            if cur_hash != meta.get("sha256"):
                violations.append(
                    f"{ch_name} [{bid}]: MODIFIED_FROZEN_BLOCK (expected {str(meta.get('sha256'))[:12]}, got {cur_hash[:12]}). "
                    f"Run `unfreeze --chapter {ch_name} --blocks {bid} --reason ...` before editing."
                )

    return (len(violations) == 0), violations, checked


def cmd_freeze(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    fa_path = find_chapter_file(root, args.chapter, "Persian")
    if not fa_path.is_file():
        print(f"ERROR: Persian chapter draft not found: {fa_path}", file=sys.stderr)
        return 1

    blocks = parse_blocks(fa_path.read_text(encoding="utf-8"))
    if not blocks:
        print(f"ERROR: No [BLOCK_ID] entries found in {fa_path}", file=sys.stderr)
        return 1

    target_ids = (
        [b.strip() for b in args.blocks.split(",") if b.strip()]
        if args.blocks
        else list(blocks.keys())
    )
    missing = [b for b in target_ids if b not in blocks]
    if missing:
        print(f"ERROR: Block(s) not found in {fa_path.name}: {', '.join(missing)}", file=sys.stderr)
        return 1

    # Refuse to freeze dirty blocks unless --force
    if not args.force:
        ap = load_audit_persian()
        if ap is not None:
            dirty: list[str] = []
            for bid in target_ids:
                res = ap.audit_text(blocks[bid], bid)
                if res.error_count > 0:
                    dirty.append(f"{bid} ({res.error_count} hard errors)")
            if dirty:
                print(
                    "FREEZE REFUSED: The following block(s) still have audit_persian hard errors:\n  - "
                    + "\n  - ".join(dirty),
                    file=sys.stderr,
                )
                return 1

    manifest = load_manifest(root)
    ch_entry = manifest.setdefault("chapters", {}).setdefault(
        args.chapter,
        {"status": "drafted", "en_blocks": len(blocks), "frozen_blocks": {}, "last_gate_pass": None},
    )
    now = utc_now()
    for bid in target_ids:
        ch_entry["frozen_blocks"][bid] = {
            "sha256": hash_block(blocks[bid]),
            "frozen_at": now,
            "note": args.note or "Verified",
        }
    ch_entry["fa_blocks"] = len(blocks)
    ch_entry["status"] = "frozen" if len(ch_entry["frozen_blocks"]) >= len(blocks) else "partial_freeze"

    # Save snapshot for Translation Visual Diff
    snap_dir = root / "Editorial Archive" / "Snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    snap_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    snap_file = snap_dir / f"{args.chapter}_Persian_{snap_stamp}.md"
    shutil.copy2(fa_path, snap_file)

    manifest.setdefault("history", []).append({
        "at": now,
        "action": "freeze",
        "chapter": args.chapter,
        "count": len(target_ids),
        "note": args.note or "Verified",
        "snapshot": snap_file.name,
    })
    save_manifest(root, manifest)

    print(f"FROZEN: {args.chapter} — locked {len(target_ids)}/{len(blocks)} block(s) (status={ch_entry['status']})")
    print(f"  - Snapshot saved: {snap_file}")
    return 0


def cmd_verify_freeze(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    ok, violations, checked = verify_freeze_internal(root, chapter_filter=args.chapter)
    if args.json:
        print(json.dumps({"ok": ok, "checked": checked, "violations": violations}, ensure_ascii=False, indent=2))
    else:
        if ok:
            print(f"FREEZE VERIFY: PASS ({checked} frozen block(s) 100% intact)")
        else:
            print(f"FREEZE VERIFY: FAIL ({len(violations)} violation(s) across {checked} frozen block(s))")
            for v in violations:
                print(f"  - {v}")
    return 0 if ok else 1


def cmd_unfreeze(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    manifest = load_manifest(root)
    ch_entry = manifest.get("chapters", {}).get(args.chapter)
    if not ch_entry:
        print(f"ERROR: Chapter '{args.chapter}' not in freeze_manifest.json", file=sys.stderr)
        return 1

    frozen_map = ch_entry.get("frozen_blocks", {})
    if args.blocks.strip().upper() == "ALL":
        removed = list(frozen_map.keys())
        frozen_map.clear()
    else:
        req = [b.strip() for b in args.blocks.split(",") if b.strip()]
        removed = [b for b in req if b in frozen_map]
        for b in removed:
            del frozen_map[b]

    ch_entry["status"] = "in_revision" if not frozen_map else "partial_freeze"
    manifest.setdefault("history", []).append({
        "at": utc_now(),
        "action": "unfreeze",
        "chapter": args.chapter,
        "blocks": removed,
        "reason": args.reason,
    })
    save_manifest(root, manifest)
    print(f"UNFROZEN: {args.chapter} — unlocked {len(removed)} block(s) (reason: {args.reason})")
    return 0


NON_PROSE_SLUGS = ("FRONT_MATTER", "BIBLIOGRAPHY", "CREDITS", "INDEX", "NOTES", "GLOSSARY", "COLOPHON", "TOC")


def is_prose_chapter(ch: str) -> bool:
    u = ch.upper()
    return not any(h in u for h in NON_PROSE_SLUGS)


def hash_file_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_record_review(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    fa_path = find_chapter_file(root, args.chapter, "Persian")
    if not fa_path.is_file():
        print(f"ERROR: Persian draft not found: {fa_path}", file=sys.stderr)
        return 1
    manifest = load_manifest(root)
    ch_entry = manifest.setdefault("chapters", {}).setdefault(
        args.chapter, {"status": "drafted", "frozen_blocks": {}, "last_gate_pass": None}
    )
    reviews = ch_entry.setdefault("reviews", {})
    file_sha = hash_file_bytes(fa_path)
    reviews[args.role] = {
        "sha256": file_sha,
        "at": utc_now(),
        "note": args.note or "",
    }
    manifest.setdefault("history", []).append(
        {"at": utc_now(), "action": f"record-review:{args.role}", "chapter": args.chapter, "note": args.note or ""}
    )
    save_manifest(root, manifest)
    print(f"Recorded {args.role} sign-off for {args.chapter} (sha256={file_sha[:12]}).")
    return 0


def cmd_verify_reviews(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    manifest = load_manifest(root)
    drafts_dir = root / "Editorial Archive" / "Chapter Drafts"
    if not drafts_dir.is_dir():
        print("REVIEW VERIFY: PASS (no chapter drafts found)")
        return 0
    required_roles = ("blind-critic", "bilingual-verify")
    missing: list[str] = []
    checked = 0
    for fa_path in sorted(drafts_dir.glob("*_Persian.md")):
        ch = fa_path.name.replace("_Persian.md", "")
        if args.chapter and ch != args.chapter:
            continue
        if not is_prose_chapter(ch):
            continue
        checked += 1
        cur_sha = hash_file_bytes(fa_path)
        reviews = manifest.get("chapters", {}).get(ch, {}).get("reviews", {})
        for role in required_roles:
            rec = reviews.get(role)
            if not rec:
                missing.append(f"MISSING_REVIEW: {ch} lacks `{role}` sign-off")
            elif rec.get("sha256") != cur_sha:
                missing.append(f"STALE_REVIEW: {ch} changed after `{role}` sign-off (re-verify & re-record)")
    if missing:
        print(f"REVIEW VERIFY: FAIL ({len(missing)} gap(s) across {checked} prose chapter(s)):")
        for m in missing:
            print(f"  - {m}")
        return 1
    print(f"REVIEW VERIFY: PASS ({checked} prose chapter(s) passed both blind-critic & bilingual-verify on current SHA-256)")
    return 0


def cmd_compress_pdf(args: argparse.Namespace) -> int:
    src = args.input_pdf.resolve()
    dst = args.output_pdf.resolve()
    if not src.is_file():
        print(f"ERROR: Source PDF not found: {src}", file=sys.stderr)
        return 1
    max_dim = int(args.max_dim)
    quality = int(args.quality)
    helper = (
        "import io, os, shutil, subprocess, tempfile, pikepdf\n"
        "from PIL import Image\n"
        f"src = {str(src)!r}\n"
        f"dst = {str(dst)!r}\n"
        f"MAX_DIM, QUALITY = {max_dim}, {quality}\n"
        "pdf = pikepdf.open(src)\n"
        "replaced = 0\n"
        "for obj in pdf.objects:\n"
        "    if not isinstance(obj, pikepdf.Stream):\n"
        "        continue\n"
        "    if obj.get('/Subtype') != pikepdf.Name.Image or '/SMask' in obj or '/Mask' in obj:\n"
        "        continue\n"
        "    if int(obj.get('/Length', 0)) < 200_000:\n"
        "        continue\n"
        "    img = pikepdf.PdfImage(obj).as_pil_image()\n"
        "    is_gray = img.mode in ('L', '1')\n"
        "    img = img.convert('L' if is_gray else 'RGB')\n"
        "    scale = min(1.0, MAX_DIM / max(img.size))\n"
        "    if scale < 1.0:\n"
        "        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.Resampling.LANCZOS)\n"
        "    buf = io.BytesIO()\n"
        "    img.save(buf, format='JPEG', quality=QUALITY, optimize=True, progressive=False)\n"
        "    obj.write(buf.getvalue(), filter=pikepdf.Name.DCTDecode)\n"
        "    obj['/Width'], obj['/Height'], obj['/BitsPerComponent'] = img.width, img.height, 8\n"
        "    obj['/ColorSpace'] = pikepdf.Name.DeviceGray if is_gray else pikepdf.Name.DeviceRGB\n"
        "    for k in ('/DecodeParms', '/Decode'):\n"
        "        if k in obj:\n"
        "            del obj[k]\n"
        "    replaced += 1\n"
        "with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tf:\n"
        "    tmp_path = tf.name\n"
        "pdf.save(tmp_path, compress_streams=True, recompress_flate=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)\n"
        "pdf.close()\n"
        "qpdf_bin = shutil.which('qpdf', path=os.environ.get('PATH', '') + os.pathsep + '/opt/homebrew/bin') or 'qpdf'\n"
        "subprocess.run([qpdf_bin, '--object-streams=generate', '--compression-level=9', tmp_path, dst], check=True)\n"
        "os.unlink(tmp_path)\n"
        "subprocess.run([qpdf_bin, '--check', dst], check=True)\n"
        "print(f'Compressed {replaced} image(s): {os.path.getsize(src)/1024/1024:.2f} MB -> {os.path.getsize(dst)/1024/1024:.2f} MB ({dst})')\n"
    )
    uv_bin = shutil.which("uv") or ("/opt/homebrew/bin/uv" if Path("/opt/homebrew/bin/uv").exists() else "uv")
    res = subprocess.run([uv_bin, "run", "--with", "pikepdf", "--with", "pillow", "python3", "-c", helper])
    return res.returncode


def cmd_gate(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    ok, violations, checked = verify_freeze_internal(root, chapter_filter=args.chapter)
    if not ok:
        print(f"GATE BLOCKED BY FREEZE VIOLATION ({len(violations)} modified frozen block(s)):")
        for v in violations:
            print(f"  - {v}")
        return 1
    if checked > 0:
        print(f"[Freeze Guard OK] {checked} frozen block(s) intact before running gates.")

    cmd = ["python3", str(SCRIPTS_DIR / "run_all_gates.py"), "--project-root", str(root), "--draft-only"]
    if args.advisory_syntax:
        cmd.append("--advisory-syntax")
    if args.advisory_slop:
        cmd.append("--advisory-slop")
    if args.verbose:
        cmd.append("-v")
    res = subprocess.run(cmd)

    if res.returncode == 0:
        manifest = load_manifest(root)
        now = utc_now()
        drafts_dir = root / "Editorial Archive" / "Chapter Drafts"
        for fa_path in sorted(drafts_dir.glob("*_Persian.md")) if drafts_dir.is_dir() else []:
            ch = fa_path.name.replace("_Persian.md", "")
            if args.chapter and ch != args.chapter:
                continue
            ch_entry = manifest.setdefault("chapters", {}).setdefault(
                ch, {"status": "drafted", "frozen_blocks": {}, "last_gate_pass": None}
            )
            ch_entry["fa_blocks"] = len(parse_blocks(fa_path.read_text(encoding="utf-8")))
            ch_entry["last_gate_pass"] = now
            if ch_entry.get("status") not in ("frozen", "partial_freeze"):
                ch_entry["status"] = "audited"
        save_manifest(root, manifest)
    return res.returncode


def cmd_status(args: argparse.Namespace) -> int:
    root = args.project_root.resolve()
    manifest = load_manifest(root)
    pp = profile_path(root)
    profile = json.loads(pp.read_text(encoding="utf-8")) if pp.is_file() else {}
    drafts_dir = root / "Editorial Archive" / "Chapter Drafts"

    discovered: set[str] = set(manifest.get("chapters", {}).keys())
    if drafts_dir.is_dir():
        for p in drafts_dir.glob("*_English.md"):
            discovered.add(p.name.replace("_English.md", ""))
        for p in drafts_dir.glob("*_Persian.md"):
            discovered.add(p.name.replace("_Persian.md", ""))

    ok, violations, checked = verify_freeze_internal(root)

    print(f"# BMP Book Status — {profile.get('book_title', manifest.get('book_title', root.name))}")
    print(f"- **Primary Pole:** `{profile.get('primary_pole', 'unset')}` | **Freeze Guard:** `{'OK' if ok else 'VIOLATION'} ({checked} locked blocks)`")
    if not discovered:
        print("\nNo chapters found yet in `Editorial Archive/Chapter Drafts/`.")
        return 0

    print("\n| Chapter | EN Blocks | FA Blocks | Frozen | Reviews (Blind/Biling) | Status | Last Gate Pass |")
    print("| :--- | :---: | :---: | :---: | :---: | :--- | :--- |")
    for ch in sorted(discovered):
        en_p = find_chapter_file(root, ch, "English")
        fa_p = find_chapter_file(root, ch, "Persian")
        en_n = len(parse_blocks(en_p.read_text(encoding="utf-8"))) if en_p.is_file() else 0
        fa_n = len(parse_blocks(fa_p.read_text(encoding="utf-8"))) if fa_p.is_file() else 0
        meta = manifest.get("chapters", {}).get(ch, {})
        fr_n = len(meta.get("frozen_blocks", {}))
        st = meta.get("status", "drafted" if fa_n else "pending")
        lg = meta.get("last_gate_pass") or "-"
        if fa_p.is_file() and is_prose_chapter(ch):
            cur_sha = hash_file_bytes(fa_p)
            revs = meta.get("reviews", {})
            b_ok = "OK" if revs.get("blind-critic", {}).get("sha256") == cur_sha else "NO"
            bi_ok = "OK" if revs.get("bilingual-verify", {}).get("sha256") == cur_sha else "NO"
            rev_str = f"{b_ok}/{bi_ok}"
        else:
            rev_str = "-"
        print(f"| {ch} | {en_n} | {fa_n} | {fr_n}/{fa_n or en_n} | `{rev_str}` | `{st}` | {lg} |")

    if violations:
        print("\n## Freeze Violations")
        for v in violations:
            print(f"- {v}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="BMP Deterministic Chapter Orchestrator & Freeze State Machine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-book", help="Initialize a BMP book workspace with profile & freeze manifest")
    p_init.add_argument("--project-root", type=Path, required=True)
    p_init.add_argument("--title", type=str, required=True)
    p_init.add_argument("--author", type=str, default="Unknown")
    p_init.add_argument("--pole", choices=("kinetic", "periodic", "satire", "hybrid"), default="kinetic")
    p_init.add_argument("--calendar", choices=("gregorian", "shamsi"), default="gregorian")
    p_init.add_argument("--overwrite-profile", action="store_true")
    p_init.set_defaults(func=cmd_init_book)

    p_prep = sub.add_parser("prepare-slice", help="Generate a token-lean Phase 2 drafting brief for a chapter")
    p_prep.add_argument("--project-root", type=Path, required=True)
    p_prep.add_argument("--chapter", type=str, required=True, help="Chapter ID (e.g. CH01)")
    p_prep.add_argument("--source", type=Path, help="Optional explicit English chapter file path")
    p_prep.add_argument("--pole", type=str, default="auto")
    p_prep.add_argument("-k", type=int, default=5, help="Number of dynamic style exemplars")
    p_prep.add_argument("--extra-bank", type=Path, action="append")
    p_prep.set_defaults(func=cmd_prepare_slice)

    p_fr = sub.add_parser("freeze", help="SHA-256 lock verified blocks/chapters in freeze_manifest.json")
    p_fr.add_argument("--project-root", type=Path, required=True)
    p_fr.add_argument("--chapter", type=str, required=True)
    p_fr.add_argument("--blocks", type=str, default="", help="Comma-separated block IDs (default: all)")
    p_fr.add_argument("--note", type=str, default="")
    p_fr.add_argument("--force", action="store_true", help="Allow freezing even if audit_persian finds hard errors")
    p_fr.set_defaults(func=cmd_freeze)

    p_vf = sub.add_parser("verify-freeze", help="Verify all frozen blocks match their SHA-256 hashes")
    p_vf.add_argument("--project-root", type=Path, required=True)
    p_vf.add_argument("--chapter", type=str, default=None)
    p_vf.add_argument("--json", action="store_true")
    p_vf.set_defaults(func=cmd_verify_freeze)

    p_un = sub.add_parser("unfreeze", help="Deliberately unfreeze specific blocks with an audit reason")
    p_un.add_argument("--project-root", type=Path, required=True)
    p_un.add_argument("--chapter", type=str, required=True)
    p_un.add_argument("--blocks", type=str, required=True, help="Comma-separated block IDs or ALL")
    p_un.add_argument("--reason", type=str, required=True)
    p_un.set_defaults(func=cmd_unfreeze)

    p_rr = sub.add_parser("record-review", help="Record SHA-256-bound Two-Brain review sign-off for a chapter")
    p_rr.add_argument("--project-root", type=Path, required=True)
    p_rr.add_argument("--chapter", type=str, required=True)
    p_rr.add_argument("--role", choices=("blind-critic", "bilingual-verify"), required=True)
    p_rr.add_argument("--note", type=str, default="")
    p_rr.set_defaults(func=cmd_record_review)

    p_vr = sub.add_parser("verify-reviews", help="Verify all prose chapters completed blind-critic & bilingual-verify on current SHA-256")
    p_vr.add_argument("--project-root", type=Path, required=True)
    p_vr.add_argument("--chapter", type=str, default=None)
    p_vr.set_defaults(func=cmd_verify_reviews)

    p_cp = sub.add_parser("compress-pdf", help="Compress large lossless images in a print PDF for WhatsApp/mobile while keeping 100%% vector text untouched")
    p_cp.add_argument("--in", dest="input_pdf", type=Path, required=True)
    p_cp.add_argument("--out", dest="output_pdf", type=Path, required=True)
    p_cp.add_argument("--max-dim", type=int, default=1400)
    p_cp.add_argument("--quality", type=int, default=80)
    p_cp.set_defaults(func=cmd_compress_pdf)

    p_gt = sub.add_parser("gate", help="Run freeze guard + strict run_all_gates.py --draft-only and update manifest")
    p_gt.add_argument("--project-root", type=Path, required=True)
    p_gt.add_argument("--chapter", type=str, default=None)
    p_gt.add_argument("--strict-syntax", action="store_true", help="Strict syntax (ON by default)")
    p_gt.add_argument("--advisory-syntax", action="store_true", help="Downgrade syntax warnings to advisory (WIP only)")
    p_gt.add_argument("--advisory-slop", action="store_true", help="Downgrade AI-slop failures to advisory (WIP only)")
    p_gt.add_argument("-v", "--verbose", action="store_true")
    p_gt.set_defaults(func=cmd_gate)

    p_st = sub.add_parser("status", help="Display book-wide production, review & freeze dashboard")
    p_st.add_argument("--project-root", type=Path, required=True)
    p_st.set_defaults(func=cmd_status)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
