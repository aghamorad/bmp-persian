#!/usr/bin/env python3
"""Deterministic Scorer, Leaderboard & Blind-Pack Generator for the BMP Golden 20 Benchmark.

Usage:
  # Export the clean English prompt sheet:
  python3 score_benchmark.py export-prompt --out /tmp/bmp_bench_en.md

  # Score one model's [BM01]..[BM20] Persian translation:
  python3 score_benchmark.py score submission.md --model-name "Claude"

  # Compare multiple models side-by-side:
  python3 score_benchmark.py compare claude.md gemini.md deepseek.md --out leaderboard.md

  # Generate a randomized blind-review packet (strips model names per passage):
  python3 score_benchmark.py blind-pack claude.md gemini.md --out blind.md --key-out key.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPTS_DIR.parent
DEFAULT_BENCHMARK = SKILL_ROOT / "benchmark" / "golden_20_en.jsonl"
BLOCK_HEADER_RE = re.compile(r"^\s*\[([A-Za-z0-9_.-]+)\]\s*(.*)$")
PROMPT_RESIDUE_RE = re.compile(
    r"\[Silence\s+Retained\]|\[End\s+of\s+Chapter\]|\[Untranslatable\]|Here\s+is\s+the\s+translation",
    re.I,
)


def load_audit_persian() -> Any:
    candidates = [
        SKILL_ROOT.parent / "natural-persian-prose" / "scripts" / "audit_persian.py",
    ]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("audit_persian", str(path))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                sys.modules["audit_persian"] = mod
                spec.loader.exec_module(mod)
                return mod
    raise RuntimeError("Could not locate audit_persian.py")


def find_scan_slop() -> Path | None:
    candidates = [
        SKILL_ROOT.parent / "avoid-ai-writing" / "scripts" / "scan_slop.py",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def load_benchmark(path: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        items.append(json.loads(raw))
    return items


def parse_submission(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".jsonl":
        out: dict[str, str] = {}
        for raw in text.splitlines():
            raw = raw.strip()
            if not raw:
                continue
            obj = json.loads(raw)
            out[str(obj["id"])] = str(obj.get("fa") or obj.get("translation") or "").strip()
        return out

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


def score_submission(
    bench: list[dict[str, Any]],
    sub_blocks: dict[str, str],
    model_name: str,
    sub_path: Path | None = None,
) -> dict[str, Any]:
    ap = load_audit_persian()

    per_block: list[dict[str, Any]] = []
    pole_totals: dict[str, list[float]] = {}
    total_hard = 0
    total_warn = 0
    total_parity = 0
    missing_count = 0

    for item in bench:
        bid = item["id"]
        pole = item["pole"]
        en = item["source_en"]
        checks = item.get("checks", {})
        fa = sub_blocks.get(bid, "")

        block_score = 100.0
        issues: list[str] = []

        if not fa:
            missing_count += 1
            block_score = 0.0
            issues.append("MISSING: block absent from submission")
        else:
            # 1. audit_persian hard errors + warnings
            res = ap.audit_text(fa, bid)
            for f in res.findings:
                if f.severity in {"ERROR", "CALQUE"}:
                    total_hard += 1
                    block_score -= 18.0
                    issues.append(f"HARD[{f.rule}]: {f.message} ({f.snippet})")
                else:
                    total_warn += 1
                    block_score -= 7.0
                    issues.append(f"WARN[{f.rule}]: {f.message} ({f.snippet})")

            # 2. Prompt residue check
            if PROMPT_RESIDUE_RE.search(fa):
                total_hard += 1
                block_score -= 25.0
                issues.append("HARD[prompt_residue]: leaked LLM scaffolding")

            # 3. Structural parity checks (em-dashes, editorial brackets, exclamation ceiling)
            clean_fa = ap.strip_fn_fa(fa)
            if "em_dashes" in checks:
                got_em = clean_fa.count("—")
                exp_em = int(checks["em_dashes"])
                if got_em != exp_em:
                    total_parity += 1
                    block_score -= 10.0
                    issues.append(f"PARITY[em_dash]: expected {exp_em}, got {got_em}")

            if "brackets" in checks:
                # Ignore [BLOCK_ID] headers (already stripped); count editorial brackets [...]
                got_br = len(re.findall(r"\[[^\]]+\]", clean_fa))
                exp_br = int(checks["brackets"])
                if got_br != exp_br:
                    total_parity += 1
                    block_score -= 10.0
                    issues.append(f"PARITY[brackets]: expected {exp_br}, got {got_br}")

            if "max_excl" in checks:
                got_ex = clean_fa.count("!")
                max_ex = int(checks["max_excl"])
                if got_ex > max_ex:
                    total_parity += 1
                    block_score -= 8.0
                    issues.append(f"PARITY[excl]: {got_ex} > max {max_ex}")

            # 4. Required & forbidden lexical traps
            req_any = checks.get("required_any") or []
            if req_any and not any(tok in clean_fa for tok in req_any):
                total_parity += 1
                block_score -= 15.0
                issues.append(f"FIDELITY[required_term]: missing one of {req_any}")

            for bad_tok in checks.get("forbidden") or []:
                if bad_tok in clean_fa:
                    total_hard += 1
                    block_score -= 18.0
                    issues.append(f"CALQUE[forbidden]: matched '{bad_tok}'")

            # 5. Length ratio sanity check (prevents silent truncation or hallucinated padding)
            ratio = len(clean_fa) / max(len(en), 1)
            min_r = float(checks.get("min_ratio", 0.52))
            max_r = float(checks.get("max_ratio", 1.85))
            if ratio < min_r or ratio > max_r:
                total_parity += 1
                block_score -= 12.0
                issues.append(f"RATIO[length]: fa/en={ratio:.2f} outside [{min_r:.2f}, {max_r:.2f}]")

        block_score = max(0.0, round(block_score, 1))
        pole_totals.setdefault(pole, []).append(block_score)
        per_block.append({
            "id": bid,
            "pole": pole,
            "title": item["title"],
            "score": block_score,
            "issues": issues,
        })

    # Optional AI-slop scan across full submission file (ignoring source-mandated em-dash parity)
    slop_hits = 0
    scan_slop = find_scan_slop()
    if scan_slop and sub_path and sub_path.is_file():
        proc = subprocess.run(
            ["python3", str(scan_slop), str(sub_path), "--lang", "fa", "--context", "humanities"],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            for ln in (proc.stdout + "\n" + proc.stderr).splitlines():
                s = ln.strip()
                if not re.match(r"^L\d+\s+\[", s):
                    continue
                if "] em-dash:" in s:
                    continue
                slop_hits += 1

    overall = round(sum(b["score"] for b in per_block) / max(len(per_block), 1), 1)
    pole_avgs = {
        p: round(sum(vals) / max(len(vals), 1), 1) for p, vals in pole_totals.items()
    }

    return {
        "model": model_name,
        "overall_score": overall,
        "covered": len(bench) - missing_count,
        "total_blocks": len(bench),
        "hard_errors": total_hard,
        "syntax_warnings": total_warn,
        "parity_issues": total_parity,
        "slop_hits": slop_hits,
        "pole_scores": pole_avgs,
        "blocks": per_block,
    }


def render_single_report(res: dict[str, Any]) -> str:
    lines = [
        f"# BMP Golden 20 Benchmark Report — {res['model']}",
        "",
        f"- **Overall Technical Score:** `{res['overall_score']} / 100`",
        f"- **Coverage:** `{res['covered']} / {res['total_blocks']}` blocks",
        f"- **Hard Errors / Calques:** `{res['hard_errors']}` | **Syntax Warnings:** `{res['syntax_warnings']}` | **Parity Issues:** `{res['parity_issues']}` | **Slop Hits:** `{res['slop_hits']}`",
        "",
        "## Pole Breakdown",
    ]
    for pole, avg in res["pole_scores"].items():
        lines.append(f"- `{pole}`: **{avg} / 100**")

    failing = [b for b in res["blocks"] if b["issues"]]
    if not failing:
        lines.append("\nAll 20 passages passed deterministic syntax, calque, and parity checks with **100.0 / 100**.")
    else:
        lines.append("\n## Flagged Passages")
        for b in failing:
            lines.append(f"- **[{b['id']}] {b['title']}** (`{b['score']}/100`):")
            for iss in b["issues"]:
                lines.append(f"  - {iss}")
    return "\n".join(lines) + "\n"


def render_leaderboard(results: list[dict[str, Any]]) -> str:
    ranked = sorted(results, key=lambda r: (-r["overall_score"], r["hard_errors"], r["syntax_warnings"]))
    lines = [
        "# BMP Golden 20 — Model Comparison Leaderboard",
        "",
        "| Rank | Model | Total | Pole A (Kinetic) | Pole B (Periodic) | Pole C (Satire) | Traps | Hard Err | Warns | Parity |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for idx, r in enumerate(ranked, 1):
        ps = r["pole_scores"]
        lines.append(
            f"| {idx} | **{r['model']}** | **{r['overall_score']}** | "
            f"{ps.get('kinetic_narrative', '-')} | {ps.get('layered_periodic', '-')} | "
            f"{ps.get('deadpan_satire', '-')} | {ps.get('structural_traps', '-')} | "
            f"{r['hard_errors']} | {r['syntax_warnings']} | {r['parity_issues']} |"
        )
    lines.append("")
    lines.append("> Technical score measures deterministic Persian syntax, calques, ZWNJ, and structural parity. Pair with `blind-pack` to judge literary voice without model bias.")
    return "\n".join(lines) + "\n"


def cmd_export_prompt(args: argparse.Namespace) -> int:
    bench = load_benchmark(args.benchmark)
    lines = [
        "# BMP Golden 20 EN→FA Literary Translation Benchmark",
        "",
        "Translate all 20 blocks below into publication-grade Iranian Persian following BMP rules.",
        "Preserve every `[BMxx]` header verbatim on its own line, keep 1:1 structural parity (`—`, `[...]`, `!`, imperial units), and output Persian ONLY (no commentary or notes).",
        "",
    ]
    for item in bench:
        lines.extend([
            f"[{item['id']}]",
            item["source_en"],
            "",
        ])
    out_txt = "\n".join(lines).rstrip() + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_txt, encoding="utf-8")
        print(f"Exported {len(bench)} benchmark passages to {args.out}")
    else:
        print(out_txt)
    return 0


def cmd_score(args: argparse.Namespace) -> int:
    bench = load_benchmark(args.benchmark)
    sub_blocks = parse_submission(args.submission)
    model_name = args.model_name or args.submission.stem
    res = score_submission(bench, sub_blocks, model_name=model_name, sub_path=args.submission)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(render_single_report(res))
    if args.min_score is not None and res["overall_score"] < args.min_score:
        return 1
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    bench = load_benchmark(args.benchmark)
    results: list[dict[str, Any]] = []
    for path in args.submissions:
        sub_blocks = parse_submission(path)
        results.append(score_submission(bench, sub_blocks, model_name=path.stem, sub_path=path))
    md = render_leaderboard(results)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
        print(f"Wrote leaderboard for {len(results)} model(s) to {args.out}")
    print(md)
    return 0


def cmd_blind_pack(args: argparse.Namespace) -> int:
    bench = load_benchmark(args.benchmark)
    rng = random.Random(args.seed)
    models = [(p.stem, parse_submission(p)) for p in args.submissions]
    labels = [f"Candidate {chr(65 + i)}" for i in range(len(models))]

    key_map: dict[str, dict[str, str]] = {}
    lines = [
        "# BMP Golden 20 — Blind Literary Voice Review Packet",
        "",
        "Read the Persian candidates cold (or compare against the English source) and pick the strongest living Iranian voice per passage. Model identities are randomized independently for each passage.",
        "",
    ]

    for item in bench:
        bid = item["id"]
        order = list(range(len(models)))
        rng.shuffle(order)
        key_map[bid] = {}
        lines.extend([
            f"---",
            f"## [{bid}] {item['title']} (`{item['pole']}`)",
            f"**English Source:** {item['source_en']}",
            f"**What to Watch For:** {item['reference_notes']}",
            "",
        ])
        for slot_idx, model_idx in enumerate(order):
            cand_label = labels[slot_idx]
            m_name, m_blocks = models[model_idx]
            key_map[bid][cand_label] = m_name
            fa_text = m_blocks.get(bid, "_[MISSING]_")
            lines.extend([
                f"### {cand_label}",
                fa_text,
                "",
            ])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    args.key_out.parent.mkdir(parents=True, exist_ok=True)
    args.key_out.write_text(json.dumps(key_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated blind review packet ({len(bench)} passages × {len(models)} models) -> {args.out}")
    print(f"Saved secret reveal key -> {args.key_out}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="BMP Golden 20 Literary Benchmark Scorer & Blind-Pack Tool")
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCHMARK, help="Path to golden_20_en.jsonl")
    sub = parser.add_subparsers(dest="command", required=True)

    p_exp = sub.add_parser("export-prompt", help="Export clean [BM01]..[BM20] English prompt sheet")
    p_exp.add_argument("--out", type=Path, help="Output Markdown path")
    p_exp.set_defaults(func=cmd_export_prompt)

    p_sc = sub.add_parser("score", help="Score a single Persian benchmark submission")
    p_sc.add_argument("submission", type=Path)
    p_sc.add_argument("--model-name", type=str, default="")
    p_sc.add_argument("--json", action="store_true")
    p_sc.add_argument("--min-score", type=float, default=None, help="Exit 1 if score < min-score")
    p_sc.set_defaults(func=cmd_score)

    p_cmp = sub.add_parser("compare", help="Compare multiple model submissions in a leaderboard")
    p_cmp.add_argument("submissions", type=Path, nargs="+")
    p_cmp.add_argument("--out", type=Path)
    p_cmp.set_defaults(func=cmd_compare)

    p_bl = sub.add_parser("blind-pack", help="Build a randomized blind reading packet + secret key")
    p_bl.add_argument("submissions", type=Path, nargs="+")
    p_bl.add_argument("--out", type=Path, required=True)
    p_bl.add_argument("--key-out", type=Path, required=True)
    p_bl.add_argument("--seed", type=int, default=2026)
    p_bl.set_defaults(func=cmd_blind_pack)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
