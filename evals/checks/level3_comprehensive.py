#!/usr/bin/env python3
"""Level 3 comprehensive eval runner for persona.

Supports three modes (plain Python 3.9+ standard library, no external packages):
  1. --consistency --repeats 3   Multi-run consistency test (pass^3 and pass@3 across Level 1 and Level 2).
  2. --calibration-prep          Prepare 8 balanced calibration reports, run AI judges, and generate review files.
  3. --calibration-score         Score completed human_labels.csv against ai_verdicts.json.

Never prints, logs, or stores API keys.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
EVALS_DIR = SCRIPT_DIR.parent
REPO_DIR = EVALS_DIR.parent
DEFAULT_CASES_FILE = EVALS_DIR / "cases" / "starter_briefs.json"
DEFAULT_RUBRICS_DIR = EVALS_DIR / "rubrics"
DEFAULT_REPEAT_DIR = EVALS_DIR / "traces" / "repeatability"
DEFAULT_CAL_DIR = EVALS_DIR / "calibration"
DEFAULT_CAL_REPORTS_DIR = DEFAULT_CAL_DIR / "reports"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import level1_simple as l1  # noqa: E402
import level2_judges as l2  # noqa: E402

RUBRIC_PLAIN_META: Dict[str, Dict[str, str]] = {
    "distinct-personas": {
        "plain_english_question": "Do the listed personas genuinely differ in stakes, budget/power, constraints, and temperament, or are they cosmetic clones with swapped names or job titles?",
        "pass_summary": "Personas genuinely differ across real stakes, resources, constraints, or instincts (for Play, clashing motivations and voices).",
        "fail_summary": "Most or all personas share the same situation, budget/stakes, worries, and reasoning, with only names or job titles swapped.",
    },
    "honest-score-spread": {
        "plain_english_question": "Do the scores and answers show honest spread, hesitation, mid scores, or genuine pushback, or is everyone cheering with 8 to 10 out of 10 praise?",
        "pass_summary": "Scores include genuine spread, mid scores, low scores, refusal, or substantive objections (not uniform 8-10 cheerleading).",
        "fail_summary": "Nearly every persona gives 8 to 10 out of 10 praise with no real pushback, hesitation, or meaningful refusal.",
    },
    "grounded-themes": {
        "plain_english_question": "Do the quotes, themes, counts, and takeaways genuinely follow from what the listed personas actually said and scored?",
        "pass_summary": "Quotes match each speaker's stance and scores, counts match the visible evidence, and takeaways follow the panel's actual feedback.",
        "fail_summary": "Quotes contradict a persona's scores or profile, counts invent consensus, or takeaways contradict what the panel said.",
    },
}


def _clean_text(text: str) -> str:
    return text.replace("\u2014", " - ").replace("\u2013", "-").replace("  ", " ").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_pct(num: int, den: int) -> str:
    if den == 0:
        return "N/A"
    return f"{round((num / den) * 100, 1):.1f}%"


def _shorten(text: str, max_len: int = 180) -> str:
    clean = _clean_text(text)
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 3].rstrip() + "..."


# ---------------------------------------------------------------------------
# PART 2: MULTI-RUN CONSISTENCY (--consistency)
# ---------------------------------------------------------------------------

def _strip_outer_fence(text: str) -> str:
    cleaned = text.strip()
    for prefix in ("```markdown", "```md", "```"):
        if cleaned.startswith(prefix) and cleaned.endswith("```"):
            return cleaned[len(prefix): -3].strip()
    return cleaned


def _generate_single_repeat(
    brief: dict,
    run_num: int,
    skill_text: str,
    out_dir: Path,
    gen_timeout: int,
    resume: bool,
) -> dict:
    out_path = out_dir / f"{brief['id']}_run{run_num}.md"
    if resume and out_path.exists() and out_path.read_text(encoding="utf-8").strip():
        text = out_path.read_text(encoding="utf-8").strip()
        return {
            "brief_id": brief["id"],
            "run_num": run_num,
            "ok": True,
            "elapsed": 0.0,
            "path": out_path,
            "chars": len(text),
            "reused": True,
        }

    prompt = (
        "Follow the SKILL instructions below EXACTLY to answer the user's request. "
        "Do NOT call any tools or ask follow-up questions; all required inputs are provided in the request. "
        "Output ONLY the final Markdown report, with no preamble or explanation before or after.\n\n"
        "--- SKILL INSTRUCTIONS ---\n"
        f"{skill_text}\n"
        "--- END SKILL INSTRUCTIONS ---\n\n"
        f"USER REQUEST:\n{brief['prompt']}"
    )

    last_err = ""
    t0 = time.time()
    for attempt in range(2):
        try:
            res = subprocess.run(
                ["claude", "-p", "--tools", "", "--max-turns", "1", prompt],
                capture_output=True,
                text=True,
                cwd=str(REPO_DIR),
                timeout=gen_timeout,
            )
            elapsed = round(time.time() - t0, 1)
            if res.returncode == 0:
                text = _strip_outer_fence(res.stdout)
                if text:
                    out_path.write_text(text + "\n", encoding="utf-8")
                    return {
                        "brief_id": brief["id"],
                        "run_num": run_num,
                        "ok": True,
                        "elapsed": elapsed,
                        "path": out_path,
                        "chars": len(text),
                        "reused": False,
                    }
                last_err = "Claude returned empty output."
            else:
                last_err = (res.stderr.strip() or res.stdout.strip() or f"exit code {res.returncode}")[:300]
        except FileNotFoundError:
            return {
                "brief_id": brief["id"],
                "run_num": run_num,
                "ok": False,
                "elapsed": 0.0,
                "path": out_path,
                "error": "Claude Code CLI ('claude') not found on PATH.",
                "reused": False,
            }
        except subprocess.TimeoutExpired:
            elapsed = round(time.time() - t0, 1)
            last_err = f"Timed out after {gen_timeout}s."
            if attempt == 0:
                continue
            return {
                "brief_id": brief["id"],
                "run_num": run_num,
                "ok": False,
                "elapsed": elapsed,
                "path": out_path,
                "error": last_err,
                "reused": False,
            }
        if attempt == 0:
            time.sleep(1.0)

    return {
        "brief_id": brief["id"],
        "run_num": run_num,
        "ok": False,
        "elapsed": round(time.time() - t0, 1),
        "path": out_path,
        "error": last_err,
        "reused": False,
    }


def run_consistency(args: argparse.Namespace) -> int:
    cases_path = Path(args.cases)
    briefs_list = json.loads(cases_path.read_text(encoding="utf-8"))
    briefs_by_id = {b["id"]: b for b in briefs_list}
    skill_text = (REPO_DIR / "SKILL.md").read_text(encoding="utf-8")

    repeat_dir = Path(args.repeat_dir)
    repeat_dir.mkdir(parents=True, exist_ok=True)
    repeats = max(1, args.repeats)

    print(f"LEVEL 3 CONSISTENCY TEST (repeats={repeats}, briefs={len(briefs_list)})")
    print("=" * 74)
    print("Generating fresh reports using current SKILL.md via Claude Code...")

    gen_jobs = [(b, r) for b in briefs_list for r in range(1, repeats + 1)]
    gen_results: Dict[Tuple[str, int], dict] = {}
    max_gen_workers = max(1, min(args.workers, len(gen_jobs)))

    with ThreadPoolExecutor(max_workers=max_gen_workers) as ex:
        fut_map = {
            ex.submit(_generate_single_repeat, b, r, skill_text, repeat_dir, args.gen_timeout, args.resume): (b["id"], r)
            for b, r in gen_jobs
        }
        for fut, key in fut_map.items():
            info = fut.result()
            gen_results[key] = info
            if info["ok"]:
                tag = "REUSED" if info.get("reused") else "OK    "
                print(f"  [{tag}] {info['brief_id']} run {info['run_num']}/{repeats} ({info['elapsed']}s, {info['chars']} chars)")
            else:
                print(f"  [FAIL  ] {info['brief_id']} run {info['run_num']}/{repeats} ({info['elapsed']}s) -> {info['error']}")

    rubrics = l2.load_rubrics(Path(args.rubrics_dir))
    if not rubrics:
        print(f"No rubrics found in {args.rubrics_dir}.", file=sys.stderr)
        return 1

    mimo_creds = l2._get_mimo_credentials()
    hermes_bin = l2._find_hermes_bin()
    if args.judge == "hermes" or (args.judge == "auto" and not (mimo_creds[0] and mimo_creds[1])):
        backend_label = "hermes chat --oneshot -Q" if hermes_bin else "unavailable"
    else:
        backend_label = f"{args.model} via Xiaomi/MiMo API" if (mimo_creds[0] and mimo_creds[1]) else "unavailable"

    print(f"\nRunning Level 1 and Level 2 ({backend_label}) on {len(gen_jobs)} generated report slot(s)...")

    # Evaluate Level 1 synchronously (instant) and collect Level 2 judge jobs in parallel.
    l1_by_key: Dict[Tuple[str, int], Tuple[bool, List[l1.CheckResult]]] = {}
    l2_jobs: List[Tuple[str, int, int, l2.Rubric, l2.ParsedReport]] = []

    for b in briefs_list:
        bid = b["id"]
        for r in range(1, repeats + 1):
            ginfo = gen_results[(bid, r)]
            if not ginfo["ok"]:
                continue
            rep_path: Path = ginfo["path"]
            l1_checks = l1.evaluate_report(rep_path, b)
            l1_ok = all(c.passed is not False for c in l1_checks)
            l1_by_key[(bid, r)] = (l1_ok, l1_checks)
            parsed = l2.ParsedReport(
                path=rep_path,
                report_text=rep_path.read_text(encoding="utf-8").strip(),
                brief_text=b.get("prompt", ""),
                flavour=b.get("flavour", ""),
                locale=b.get("locale", ""),
                expected_verdicts={},
            )
            for rub_idx, rub in enumerate(rubrics):
                l2_jobs.append((bid, r, rub_idx, rub, parsed))

    l2_matrix: Dict[Tuple[str, int, int], l2.JudgeOutcome] = {}
    if l2_jobs:
        max_j_workers = max(1, min(args.judge_workers, len(l2_jobs)))
        with ThreadPoolExecutor(max_workers=max_j_workers) as ex:
            fmap = {
                ex.submit(
                    l2.judge_one, rub, parsed, args.judge, args.model, args.judge_timeout, mimo_creds, hermes_bin
                ): (bid, r, rub_idx)
                for bid, r, rub_idx, rub, parsed in l2_jobs
            }
            for fut, key in fmap.items():
                l2_matrix[key] = fut.result()

    # Summarise per brief and overall.
    lines: List[str] = []
    lines.append("")
    lines.append("LEVEL 3 MULTI-RUN CONSISTENCY SCORECARD (pass^3 and pass@3)")
    lines.append("=" * 78)
    lines.append(f"Generated per brief: {repeats} fresh run(s) saved in evals/traces/repeatability/")
    lines.append(f"Level 2 judge backend: {backend_label}")
    lines.append("")

    overall_pass_all_runs = 0
    overall_total_briefs = len(briefs_list)
    overall_runs_passed = 0
    overall_runs_total = len(gen_jobs)
    overall_l1_runs_passed = 0
    overall_l2_rubrics_passed = 0
    overall_l2_rubrics_total = 0

    for b in briefs_list:
        bid = b["id"]
        title = b.get("title", bid)
        runs_passed_both = 0
        l1_passed = 0
        l2_rub_passed_brief = 0
        l2_rub_total_brief = 0
        fail_details: List[str] = []

        for r in range(1, repeats + 1):
            ginfo = gen_results[(bid, r)]
            if not ginfo["ok"]:
                l2_rub_total_brief += len(rubrics)
                fail_details.append(f"Run {r}: generation failed ({_clean_text(ginfo.get('error', 'unknown error'))})")
                continue

            l1_ok, l1_checks = l1_by_key[(bid, r)]
            if l1_ok:
                l1_passed += 1
                overall_l1_runs_passed += 1
            else:
                l1_fails = [f"{c.name}: {_clean_text(c.detail)}" for c in l1_checks if c.passed is False]
                fail_details.append(f"Run {r} (Level 1 FAIL): " + "; ".join(l1_fails))

            run_l2_ok = True
            for rub_idx, rub in enumerate(rubrics):
                l2_rub_total_brief += 1
                overall_l2_rubrics_total += 1
                out = l2_matrix[(bid, r, rub_idx)]
                if out.verdict == "PASS":
                    l2_rub_passed_brief += 1
                    overall_l2_rubrics_passed += 1
                else:
                    run_l2_ok = False
                    fail_details.append(f"Run {r} (Level 2 FAIL on {rub.rubric_id}): {_shorten(out.reasoning, 220)}")

            if l1_ok and run_l2_ok:
                runs_passed_both += 1
                overall_runs_passed += 1

        all_passed = (runs_passed_both == repeats)
        if all_passed:
            overall_pass_all_runs += 1

        pass_pow_label = f"PASS ({repeats}/{repeats})" if all_passed else f"FAIL ({runs_passed_both}/{repeats})"
        pass_at_label = f"{runs_passed_both} of {repeats} passed" + (" (at least 1 passed)" if runs_passed_both > 0 else " (0 passed)")

        lines.append(f"[{bid}] {title}")
        lines.append(f"  - Combined pass^{repeats} (all {repeats} runs passed both Level 1 & Level 2): {pass_pow_label}")
        lines.append(f"  - Combined pass@{repeats} (individual runs passing both levels): {pass_at_label}")
        lines.append(f"  - Level 1 pass rate: {l1_passed}/{repeats} ({_safe_pct(l1_passed, repeats)})")
        lines.append(f"  - Level 2 rubric pass rate: {l2_rub_passed_brief}/{l2_rub_total_brief} ({_safe_pct(l2_rub_passed_brief, l2_rub_total_brief)})")
        if fail_details:
            lines.append("  - Specific failure reasons:")
            for fd in fail_details:
                lines.append(f"      * {fd}")
        else:
            lines.append("  - Specific failure reasons: None (every run passed every Level 1 and Level 2 check).")
        lines.append("")

    lines.append("-" * 78)
    lines.append(
        f"Overall pass^{repeats}: {overall_pass_all_runs} of {overall_total_briefs} brief(s) passed all {repeats} of {repeats} runs."
    )
    lines.append(
        f"Overall runs passing both levels (pass@{repeats}): {overall_runs_passed} of {overall_runs_total} ({_safe_pct(overall_runs_passed, overall_runs_total)})."
    )
    lines.append(f"Overall Level 1 pass rate: {overall_l1_runs_passed} of {overall_runs_total} runs ({_safe_pct(overall_l1_runs_passed, overall_runs_total)}).")
    lines.append(f"Overall Level 2 rubric pass rate: {overall_l2_rubrics_passed} of {overall_l2_rubrics_total} judgements ({_safe_pct(overall_l2_rubrics_passed, overall_l2_rubrics_total)}).")

    scorecard_text = "\n".join(lines)
    print(scorecard_text)

    if args.save:
        save_path = Path(args.save)
        if not save_path.is_absolute():
            save_path = Path.cwd() / save_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        md_lines = [
            "# Level 3 Multi-Run Consistency Scorecard",
            "",
            f"Generated by running `python3 evals/checks/level3_comprehensive.py --consistency --repeats {repeats}`.",
            "",
            "## Plain-English Summary",
            "",
            f"- **What this tested:** {repeats} fresh runs of each of the {overall_total_briefs} starter briefs ({overall_runs_total} reports total), each checked against all 8 Level 1 rules and all 3 Level 2 AI rubrics.",
            f"- **Strict consistency (pass^{repeats}):** {overall_pass_all_runs} of {overall_total_briefs} brief(s) passed every single run.",
            f"- **Individual run pass rate (pass@{repeats}):** {overall_runs_passed} of {overall_runs_total} reports passed both Level 1 and Level 2 ({_safe_pct(overall_runs_passed, overall_runs_total)}).",
            f"- **Level 1 run pass rate:** {overall_l1_runs_passed} of {overall_runs_total} ({_safe_pct(overall_l1_runs_passed, overall_runs_total)}).",
            f"- **Level 2 rubric pass rate:** {overall_l2_rubrics_passed} of {overall_l2_rubrics_total} judgements ({_safe_pct(overall_l2_rubrics_passed, overall_l2_rubrics_total)}).",
            "",
            "## Detailed Consistency Breakdown",
            "",
            "```text",
            scorecard_text,
            "```",
            "",
        ]
        save_path.write_text("\n".join(md_lines), encoding="utf-8")
        print(f"\nSaved consistency scorecard to: {save_path}")

    return 0 if overall_pass_all_runs == overall_total_briefs else 1


# ---------------------------------------------------------------------------
# PART 1 PREP: HUMAN CALIBRATION PREPARATION (--calibration-prep)
# ---------------------------------------------------------------------------

def _load_calibration_reports(reports_dir: Path) -> List[dict]:
    if not reports_dir.exists():
        return []
    items: List[dict] = []
    for md in sorted(reports_dir.glob("*.md")):
        raw = md.read_text(encoding="utf-8")
        meta, body = l2._parse_frontmatter(raw)
        rid = meta.get("report_id") or md.stem
        items.append({
            "report_id": rid,
            "title": meta.get("title", rid),
            "flavour": meta.get("flavour") or meta.get("flavor") or "research",
            "locale": meta.get("locale", "global"),
            "brief_summary": meta.get("brief_summary", ""),
            "path": str(md),
            "report_markdown": body,
        })
    return items


def _human_labels_has_answers(csv_path: Path) -> bool:
    if not csv_path.exists():
        return False
    try:
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if (row.get("human_verdict") or "").strip():
                    return True
    except OSError:
        return False
    return False


def _build_review_sheet_md(review_items: List[dict]) -> str:
    lines: List[str] = []
    lines.append("# Level 3 Human Calibration Review Sheet (Plain English)")
    lines.append("")
    lines.append("## How to use this sheet")
    lines.append("")
    lines.append("Read each of the 8 synthetic persona reports below and judge it against the 3 plain-English rules. Mark `PASS` or `FAIL` for each rule in `evals/calibration/human_labels.csv` (or via the Chrome click-through review page if provided). Do not worry about spelling or headings; Level 1 already checks those. Judge only these 3 things:")
    lines.append("")
    first_rubrics = review_items[0]["rubrics"] if review_items else []
    for idx, r in enumerate(first_rubrics, start=1):
        lines.append(f"{idx}. **{r['title']} (`{r['rubric_id']}`):** {r['plain_english_question']}")
        lines.append(f"   - **PASS if:** {r['pass_summary']}")
        lines.append(f"   - **FAIL if:** {r['fail_summary']}")
    lines.append("")
    lines.append("---")
    lines.append("")

    for idx, item in enumerate(review_items, start=1):
        lines.append(f"## Report {idx} of {len(review_items)}: {item['title']} (`{item['report_id']}`)")
        lines.append("")
        lines.append(f"- **Brief:** {item['brief_summary']}")
        lines.append(f"- **Flavour / locale:** {item['flavour']} / {item['locale']}")
        lines.append("")
        lines.append("### Your judgement for this report")
        lines.append("")
        lines.append("| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |")
        lines.append("|---|---|---|")
        for r in item["rubrics"]:
            lines.append(f"| {r['title']} (`{r['rubric_id']}`) | | |")
        lines.append("")
        lines.append("### Full report text")
        lines.append("")
        lines.append("```markdown")
        lines.append(item["report_markdown"])
        lines.append("```")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def run_calibration_prep(args: argparse.Namespace) -> int:
    reports_dir = Path(args.cal_reports_dir)
    out_dir = Path(args.cal_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cal_reports = _load_calibration_reports(reports_dir)
    if not cal_reports:
        print(f"No calibration reports found in {reports_dir}.", file=sys.stderr)
        return 1

    rubrics = l2.load_rubrics(Path(args.rubrics_dir))
    if not rubrics:
        print(f"No rubrics found in {args.rubrics_dir}.", file=sys.stderr)
        return 1

    mimo_creds = l2._get_mimo_credentials()
    hermes_bin = l2._find_hermes_bin()
    if args.judge == "hermes" or (args.judge == "auto" and not (mimo_creds[0] and mimo_creds[1])):
        backend_label = "hermes chat --oneshot -Q" if hermes_bin else "unavailable"
    else:
        backend_label = f"{args.model} via Xiaomi/MiMo API" if (mimo_creds[0] and mimo_creds[1]) else "unavailable"

    print(f"LEVEL 3 CALIBRATION PREP ({len(cal_reports)} reports x {len(rubrics)} rubrics = {len(cal_reports) * len(rubrics)} AI judgements)")
    print("=" * 78)
    print(f"Running Level 2 AI judges ({backend_label}) on all {len(cal_reports)} calibration reports...")

    jobs: List[Tuple[int, int, l2.Rubric, dict]] = []
    for r_idx, item in enumerate(cal_reports):
        for rub_idx, rub in enumerate(rubrics):
            jobs.append((r_idx, rub_idx, rub, item))

    matrix: Dict[Tuple[int, int], l2.JudgeOutcome] = {}
    max_workers = max(1, min(args.judge_workers, len(jobs)))
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        fmap = {
            ex.submit(
                l2.judge_one,
                rub,
                l2.ParsedReport(
                    path=Path(item["path"]),
                    report_text=item["report_markdown"],
                    brief_text=item["brief_summary"],
                    flavour=item["flavour"],
                    locale=item["locale"],
                    expected_verdicts={},
                ),
                args.judge,
                args.model,
                args.judge_timeout,
                mimo_creds,
                hermes_bin,
            ): (r_idx, rub_idx)
            for r_idx, rub_idx, rub, item in jobs
        }
        for fut, key in fmap.items():
            matrix[key] = fut.result()

    # 1. Save ai_verdicts.json
    ai_items: List[dict] = []
    review_items: List[dict] = []
    rubrics_meta = [
        {
            "rubric_id": rub.rubric_id,
            "title": rub.title,
            "version": rub.version,
            "plain_english_question": RUBRIC_PLAIN_META.get(rub.rubric_id, {}).get(
                "plain_english_question", rub.title
            ),
            "pass_summary": RUBRIC_PLAIN_META.get(rub.rubric_id, {}).get("pass_summary", ""),
            "fail_summary": RUBRIC_PLAIN_META.get(rub.rubric_id, {}).get("fail_summary", ""),
        }
        for rub in rubrics
    ]

    for r_idx, item in enumerate(cal_reports):
        verdicts_map: Dict[str, dict] = {}
        for rub_idx, rub in enumerate(rubrics):
            out = matrix[(r_idx, rub_idx)]
            verdicts_map[rub.rubric_id] = {
                "verdict": out.verdict,
                "reasoning": _clean_text(out.reasoning),
                "elapsed_s": out.elapsed_s,
            }
        ai_items.append({
            "report_id": item["report_id"],
            "title": item["title"],
            "flavour": item["flavour"],
            "locale": item["locale"],
            "brief_summary": item["brief_summary"],
            "ai_verdicts": verdicts_map,
        })
        review_items.append({
            "report_id": item["report_id"],
            "title": item["title"],
            "flavour": item["flavour"],
            "locale": item["locale"],
            "brief_summary": item["brief_summary"],
            "report_markdown": item["report_markdown"],
            "rubrics": rubrics_meta,
        })

    ai_verdicts_payload = {
        "generated_at": _utc_now_iso(),
        "judge_backend": backend_label,
        "rubrics": [{"rubric_id": r.rubric_id, "title": r.title, "version": r.version} for r in rubrics],
        "items": ai_items,
    }
    ai_path = out_dir / "ai_verdicts.json"
    ai_path.write_text(json.dumps(ai_verdicts_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Create human_labels.csv (preserve existing filled-in human verdicts if already filled!)
    labels_path = out_dir / "human_labels.csv"
    if _human_labels_has_answers(labels_path):
        print(f"  [PRESERVED] {labels_path} already has human verdicts filled in; keeping untouched.")
    else:
        with open(labels_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["report_id", "rubric_id", "human_verdict", "notes"])
            for item in cal_reports:
                for rub in rubrics:
                    writer.writerow([item["report_id"], rub.rubric_id, "", ""])
        print(f"  [CREATED  ] {labels_path} ({len(cal_reports) * len(rubrics)} blank rows)")

    # 3. Create review_items.json (blind: no AI verdicts included)
    review_items_path = out_dir / "review_items.json"
    review_items_path.write_text(json.dumps(review_items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [CREATED  ] {review_items_path} ({len(review_items)} items ready for Chrome review page)")

    # 4. Create review_sheet.md (plain-English Markdown fallback)
    review_sheet_path = out_dir / "review_sheet.md"
    review_sheet_path.write_text(_build_review_sheet_md(review_items), encoding="utf-8")
    print(f"  [CREATED  ] {review_sheet_path}")

    # Print concise summary of AI verdicts
    print(f"  [CREATED  ] {ai_path}")
    print("")
    print("AI JUDGE VERDICTS SUMMARY (for comparison once you finish human review)")
    print("-" * 78)
    counts_by_rubric: Dict[str, Dict[str, int]] = {r.rubric_id: {"PASS": 0, "FAIL": 0, "ERROR": 0} for r in rubrics}
    error_count = 0
    for item in ai_items:
        parts = []
        for rub in rubrics:
            v = item["ai_verdicts"][rub.rubric_id]["verdict"]
            counts_by_rubric[rub.rubric_id][v] = counts_by_rubric[rub.rubric_id].get(v, 0) + 1
            if v == "ERROR":
                error_count += 1
            parts.append(f"{rub.rubric_id}={v}")
        print(f"  {item['report_id']:<40} | " + " | ".join(parts))

    print("")
    print("Per-rubric AI totals:")
    for rub in rubrics:
        c = counts_by_rubric[rub.rubric_id]
        print(f"  - {rub.rubric_id:<22}: PASS={c['PASS']}, FAIL={c['FAIL']}" + (f", ERROR={c['ERROR']}" if c["ERROR"] else ""))

    return 0 if error_count == 0 else 1


# ---------------------------------------------------------------------------
# PART 1 SCORING: HUMAN CALIBRATION SCORING (--calibration-score)
# ---------------------------------------------------------------------------

def run_calibration_score(args: argparse.Namespace) -> int:
    labels_path = Path(args.labels)
    ai_path = Path(args.ai)
    if not labels_path.exists():
        print(f"Human labels file not found: {labels_path}", file=sys.stderr)
        return 1
    if not ai_path.exists():
        print(f"AI verdicts file not found: {ai_path}", file=sys.stderr)
        return 1

    ai_data = json.loads(ai_path.read_text(encoding="utf-8"))
    ai_lookup: Dict[Tuple[str, str], dict] = {}
    ai_order: List[Tuple[str, str]] = []
    ai_meta: Dict[str, dict] = {}
    for item in ai_data.get("items", []):
        rid = item["report_id"]
        ai_meta[rid] = item
        for rub_id, vinfo in item.get("ai_verdicts", {}).items():
            key = (rid, rub_id)
            ai_lookup[key] = vinfo
            ai_order.append(key)

    human_rows: Dict[Tuple[str, str], Tuple[str, str]] = {}
    invalid_rows: List[str] = []
    with open(labels_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        expected_cols = {"report_id", "rubric_id", "human_verdict", "notes"}
        if not reader.fieldnames or not expected_cols.issubset(set(reader.fieldnames)):
            print(
                f"Invalid CSV columns in {labels_path}. Expected: report_id,rubric_id,human_verdict,notes",
                file=sys.stderr,
            )
            return 1
        for row in reader:
            rid = (row.get("report_id") or "").strip()
            rub_id = (row.get("rubric_id") or "").strip()
            hv = (row.get("human_verdict") or "").strip().upper()
            notes = (row.get("notes") or "").strip()
            human_rows[(rid, rub_id)] = (hv, notes)

    missing_keys = [k for k in ai_order if k not in human_rows]
    blank_or_bad: List[str] = []
    for k in ai_order:
        if k in human_rows:
            hv, _ = human_rows[k]
            if hv not in ("PASS", "FAIL"):
                blank_or_bad.append(f"{k[0]} / {k[1]} (got {hv!r})")

    if missing_keys or blank_or_bad:
        print("Cannot compute calibration score yet: human labels are incomplete.", file=sys.stderr)
        print(f"  Expected {len(ai_order)} rows ({len(ai_order) - len(blank_or_bad)} valid PASS/FAIL, {len(blank_or_bad)} blank or invalid).", file=sys.stderr)
        if missing_keys:
            print(f"  Missing rows: {len(missing_keys)}", file=sys.stderr)
        for msg in blank_or_bad[:8]:
            print(f"    - {msg}", file=sys.stderr)
        if len(blank_or_bad) > 8:
            print(f"    ... and {len(blank_or_bad) - 8} more.", file=sys.stderr)
        return 1

    total = len(ai_order)
    agreed = 0
    tp = 0  # Human PASS, AI PASS
    fn = 0  # Human PASS, AI FAIL
    tn = 0  # Human FAIL, AI FAIL
    fp = 0  # Human FAIL, AI PASS
    disagreements: List[dict] = []
    per_rubric: Dict[str, Dict[str, int]] = {}

    for rid, rub_id in ai_order:
        hv, notes = human_rows[(rid, rub_id)]
        ai_v = str(ai_lookup[(rid, rub_id)]["verdict"]).strip().upper()
        ai_reason = _clean_text(str(ai_lookup[(rid, rub_id)].get("reasoning", "")))

        stats = per_rubric.setdefault(rub_id, {"total": 0, "agreed": 0, "human_pass": 0, "tp": 0, "human_fail": 0, "tn": 0})
        stats["total"] += 1

        if hv == "PASS":
            stats["human_pass"] += 1
            if ai_v == "PASS":
                tp += 1
                stats["tp"] += 1
                agreed += 1
                stats["agreed"] += 1
            else:
                fn += 1
                disagreements.append({
                    "report_id": rid,
                    "rubric_id": rub_id,
                    "human_verdict": hv,
                    "ai_verdict": ai_v,
                    "notes": notes,
                    "ai_reasoning": ai_reason,
                })
        else:  # hv == "FAIL"
            stats["human_fail"] += 1
            if ai_v == "FAIL":
                tn += 1
                stats["tn"] += 1
                agreed += 1
                stats["agreed"] += 1
            else:
                fp += 1
                disagreements.append({
                    "report_id": rid,
                    "rubric_id": rub_id,
                    "human_verdict": hv,
                    "ai_verdict": ai_v,
                    "notes": notes,
                    "ai_reasoning": ai_reason,
                })

    lines: List[str] = []
    lines.append("LEVEL 3 HUMAN CALIBRATION SCORECARD")
    lines.append("=" * 74)
    lines.append(f"AI judge backend: {ai_data.get('judge_backend', 'unknown')}")
    lines.append(f"Total human vs AI comparisons: {total} ({total - len(disagreements)} agreed, {len(disagreements)} disagreed)")
    lines.append("")
    lines.append("OVERALL METRICS (Plain English)")
    lines.append("-" * 74)
    lines.append(f"  - Overall agreement rate: {agreed} of {total} ({_safe_pct(agreed, total)})")
    lines.append(f"  - Catching good reports when human says PASS (TPR): {tp} of {tp + fn} ({_safe_pct(tp, tp + fn)})")
    lines.append(f"  - Catching bad reports when human says FAIL (TNR):  {tn} of {tn + fp} ({_safe_pct(tn, tn + fp)})")
    lines.append("")
    lines.append("PER-RUBRIC BREAKDOWN")
    lines.append("-" * 74)
    for rub_id, s in per_rubric.items():
        lines.append(
            f"  - {rub_id:<22} | Agreement: {s['agreed']}/{s['total']} ({_safe_pct(s['agreed'], s['total'])}) "
            f"| Good-report match (TPR): {s['tp']}/{s['human_pass']} ({_safe_pct(s['tp'], s['human_pass'])}) "
            f"| Bad-report match (TNR): {s['tn']}/{s['human_fail']} ({_safe_pct(s['tn'], s['human_fail'])})"
        )
    lines.append("")
    lines.append("DISAGREEMENTS (Side by Side)")
    lines.append("-" * 74)
    if not disagreements:
        lines.append("  None. The AI judge matched every single human label across all 24 checks.")
    else:
        for d in disagreements:
            lines.append(f"  * {d['report_id']} / {d['rubric_id']}")
            lines.append(f"      Human: {d['human_verdict']} | AI: {d['ai_verdict']}")
            if d["notes"]:
                lines.append(f"      Human note: {_clean_text(d['notes'])}")
            lines.append(f"      AI reason:  {d['ai_reasoning']}")
            lines.append("")

    scorecard_text = "\n".join(lines).rstrip()
    print(scorecard_text)

    if args.save:
        save_path = Path(args.save)
        if not save_path.is_absolute():
            save_path = Path.cwd() / save_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        md_lines = [
            "# Level 3 Human Calibration Scorecard",
            "",
            "Generated by running `python3 evals/checks/level3_comprehensive.py --calibration-score`.",
            "",
            "```text",
            scorecard_text,
            "```",
            "",
        ]
        save_path.write_text("\n".join(md_lines), encoding="utf-8")
        print(f"\nSaved calibration scorecard to: {save_path}")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Level 3 comprehensive eval runner for persona (consistency + human calibration)."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--consistency",
        action="store_true",
        help="Run multi-run consistency test (pass^3 and pass@3 across Level 1 and Level 2).",
    )
    mode.add_argument(
        "--calibration-prep",
        action="store_true",
        help="Run AI judges on the 8 calibration reports and create review_items.json, ai_verdicts.json, human_labels.csv, and review_sheet.md.",
    )
    mode.add_argument(
        "--calibration-score",
        action="store_true",
        help="Compare completed human_labels.csv against ai_verdicts.json and print/save a plain-English calibration scorecard.",
    )

    parser.add_argument("--repeats", type=int, default=3, help="Number of repeated runs per brief for --consistency (default: 3).")
    parser.add_argument("--cases", default=str(DEFAULT_CASES_FILE), help="Path to starter_briefs.json.")
    parser.add_argument("--repeat-dir", default=str(DEFAULT_REPEAT_DIR), help="Output directory for repeated reports.")
    parser.add_argument("--gen-timeout", type=int, default=420, help="Per-report generation timeout in seconds (default: 420).")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent generation workers (default: 3).")
    parser.add_argument("--resume", action="store_true", help="Reuse existing files in repeat-dir if present.")

    parser.add_argument("--rubrics-dir", default=str(DEFAULT_RUBRICS_DIR), help="Directory containing Level 2 rubrics.")
    parser.add_argument("--judge", choices=("auto", "mimo", "hermes"), default="auto", help="Level 2 judge backend.")
    parser.add_argument("--model", default=l2.DEFAULT_MODEL, help="Model name for MiMo API judge.")
    parser.add_argument("--judge-timeout", type=int, default=90, help="Per-judge-call timeout in seconds.")
    parser.add_argument("--judge-workers", type=int, default=4, help="Concurrent Level 2 judge calls.")

    parser.add_argument("--cal-reports-dir", default=str(DEFAULT_CAL_REPORTS_DIR), help="Folder containing calibration .md reports.")
    parser.add_argument("--cal-dir", default=str(DEFAULT_CAL_DIR), help="Folder for calibration JSON/CSV/Markdown outputs.")
    parser.add_argument("--labels", default=str(DEFAULT_CAL_DIR / "human_labels.csv"), help="Path to human_labels.csv.")
    parser.add_argument("--ai", default=str(DEFAULT_CAL_DIR / "ai_verdicts.json"), help="Path to ai_verdicts.json.")
    parser.add_argument("--save", metavar="PATH", help="Optional path to save scorecard Markdown.")

    args = parser.parse_args()

    if args.consistency:
        return run_consistency(args)
    if args.calibration_prep:
        return run_calibration_prep(args)
    if args.calibration_score:
        return run_calibration_score(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
