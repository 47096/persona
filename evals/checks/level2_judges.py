#!/usr/bin/env python3
"""Level 2 (AI Rubric) judge runner for persona Markdown reports.

Loads narrow plain-English rubrics from evals/rubrics/*.md, evaluates reports
using an LLM judge (Xiaomi/MiMo OpenAI-compatible API by default, with Hermes CLI
fallback), and prints a plain-English scorecard.

Compatible with Python 3.9+ standard library only. Never prints or stores API keys.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
EVALS_DIR = SCRIPT_DIR.parent
DEFAULT_RUBRICS_DIR = EVALS_DIR / "rubrics"
DEFAULT_OBSERVED_DIR = EVALS_DIR / "traces" / "observed"
DEFAULT_SAMPLES_DIR = EVALS_DIR / "traces" / "level2_samples"
DEFAULT_CASES_FILE = EVALS_DIR / "cases" / "starter_briefs.json"
DEFAULT_MODEL = "mimo-v2.6-pro"

EN_DASH = "\u2013"
EM_DASH = "\u2014"


@dataclass
class Rubric:
    rubric_id: str
    title: str
    version: str
    failure_mode: str
    instructions: str
    path: Path


@dataclass
class ParsedReport:
    path: Path
    report_text: str
    brief_text: str
    flavour: str
    locale: str
    expected_verdicts: Dict[str, str]


@dataclass
class JudgeOutcome:
    rubric_id: str
    rubric_title: str
    verdict: str  # "PASS", "FAIL", or "ERROR"
    reasoning: str
    elapsed_s: float
    expected_verdict: Optional[str] = None

    @property
    def matched_expectation(self) -> Optional[bool]:
        if self.expected_verdict is None:
            return None
        return self.verdict == self.expected_verdict


def _read_dotenv(env_path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not env_path.exists():
        return values
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            values[key] = val
    except OSError:
        return {}
    return values


def _get_mimo_credentials() -> Tuple[Optional[str], Optional[str]]:
    api_key = os.environ.get("XIAOMI_API_KEY", "").strip()
    base_url = os.environ.get("XIAOMI_BASE_URL", "").strip()
    if not api_key or not base_url:
        dotenv = _read_dotenv(Path.home() / ".hermes" / ".env")
        if not api_key:
            api_key = dotenv.get("XIAOMI_API_KEY", "").strip() or dotenv.get("MIMO_API_KEY", "").strip()
        if not base_url:
            base_url = dotenv.get("XIAOMI_BASE_URL", "").strip()
    if api_key and base_url:
        return api_key, base_url.rstrip("/")
    return None, None


def _find_hermes_bin() -> Optional[str]:
    found = shutil.which("hermes")
    if found:
        return found
    candidate = Path.home() / ".hermes" / "hermes-agent" / ".hermes" / "bin" / "hermes"
    if candidate.exists():
        return str(candidate)
    return None


def _parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text.strip()
    meta: Dict[str, str] = {}
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
        if ":" in lines[idx]:
            k, v = lines[idx].split(":", 1)
            meta[k.strip().lower()] = v.strip()
    if end_idx is None:
        return {}, text.strip()
    body = "\n".join(lines[end_idx + 1:]).strip()
    return meta, body


def load_rubrics(rubrics_dir: Path, selected_ids: Optional[List[str]] = None) -> List[Rubric]:
    if not rubrics_dir.exists():
        return []
    rubrics: List[Rubric] = []
    for path in sorted(rubrics_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(raw)
        rid = meta.get("id") or path.stem
        if selected_ids and rid not in selected_ids:
            continue
        rubrics.append(
            Rubric(
                rubric_id=rid,
                title=meta.get("title", rid),
                version=meta.get("version", "v1.0"),
                failure_mode=meta.get("failure_mode", ""),
                instructions=body,
                path=path,
            )
        )
    return rubrics


def load_briefs(cases_path: Path) -> Dict[str, dict]:
    if not cases_path.exists():
        return {}
    try:
        items = json.loads(cases_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(items, list):
        return {}
    return {item["id"]: item for item in items if isinstance(item, dict) and "id" in item}


def load_report(path: Path, briefs: Dict[str, dict]) -> ParsedReport:
    raw = path.read_text(encoding="utf-8")
    meta, body = _parse_frontmatter(raw)
    brief_text = meta.get("brief", "")
    flavour = meta.get("flavour", "")
    locale = meta.get("locale", "")
    expected: Dict[str, str] = {}

    for k, v in meta.items():
        if k.startswith("expected_"):
            rid = k[len("expected_"):]
            expected[rid] = v.strip().upper().replace("_", "-")

    if not brief_text and path.stem in briefs:
        b = briefs[path.stem]
        brief_text = b.get("prompt", "")
        if not flavour:
            flavour = b.get("flavour", "")
        if not locale:
            locale = b.get("locale", "")

    return ParsedReport(
        path=path,
        report_text=body,
        brief_text=brief_text,
        flavour=flavour,
        locale=locale,
        expected_verdicts=expected,
    )


def _build_judge_prompt(rubric: Rubric, report: ParsedReport) -> Tuple[str, str]:
    system_prompt = (
        "You are a strict, impartial AI evaluator grading a synthetic persona report against ONE narrow rubric. "
        "Follow the rubric rules closely, reason step by step first, and output ONLY one valid JSON object "
        'with exact keys {"reasoning": "...", "verdict": "PASS" | "FAIL"}.'
    )
    context_lines: List[str] = []
    if report.brief_text:
        context_lines.append(f"Original user brief: {report.brief_text}")
    if report.flavour:
        context_lines.append(f"Report flavour: {report.flavour}")
    if report.locale:
        context_lines.append(f"Requested locale: {report.locale}")
    context_block = "\n".join(context_lines) if context_lines else "Original brief not supplied; infer flavour and context from the report."

    user_prompt = (
        f"--- RUBRIC ({rubric.rubric_id} {rubric.version}) ---\n"
        f"{rubric.instructions}\n\n"
        f"--- BRIEF CONTEXT ---\n"
        f"{context_block}\n\n"
        f"--- PERSONA REPORT TO EVALUATE ({report.path.name}) ---\n"
        f"{report.report_text}\n"
        f"--- END PERSONA REPORT ---\n\n"
        'Remember: reason first, then return ONLY valid JSON: {"reasoning": "...", "verdict": "PASS" | "FAIL"}.'
    )
    return system_prompt, user_prompt


def _extract_json_object(raw: str) -> Dict[str, Any]:
    text = raw.strip()
    # Strip markdown code fences if present.
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start: end + 1]
    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise ValueError("Judge response JSON was not an object.")
    verdict = str(obj.get("verdict", "")).strip().upper()
    reasoning = str(obj.get("reasoning", "")).strip()
    if verdict not in ("PASS", "FAIL"):
        raise ValueError(f"Invalid verdict value: {verdict!r}")
    if not reasoning:
        raise ValueError("Judge response missing non-empty 'reasoning'.")
    return {"reasoning": reasoning, "verdict": verdict}


def _call_mimo_api(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout: int,
) -> str:
    payload = json.dumps({
        "model": model,
        "temperature": 0.0,
        "seed": 42,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("MiMo API returned no choices.")
    content = choices[0].get("message", {}).get("content", "")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("MiMo API returned empty message content.")
    return content


def _call_hermes_cli(hermes_bin: str, full_prompt: str, timeout: int) -> str:
    res = subprocess.run(
        [hermes_bin, "chat", "-q", full_prompt, "--oneshot", "-Q"],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        err = (res.stderr.strip() or res.stdout.strip() or f"exit code {res.returncode}")[:300]
        raise RuntimeError(f"Hermes CLI judge failed: {err}")
    out = res.stdout.strip()
    if not out:
        raise RuntimeError("Hermes CLI judge returned empty output.")
    return out


def judge_one(
    rubric: Rubric,
    report: ParsedReport,
    judge_mode: str,
    model: str,
    timeout: int,
    mimo_creds: Tuple[Optional[str], Optional[str]],
    hermes_bin: Optional[str],
) -> JudgeOutcome:
    system_prompt, user_prompt = _build_judge_prompt(rubric, report)
    t0 = time.time()
    api_key, base_url = mimo_creds
    expected = report.expected_verdicts.get(rubric.rubric_id)

    use_mimo = False
    use_hermes = False
    if judge_mode == "mimo":
        if not api_key or not base_url:
            return JudgeOutcome(
                rubric.rubric_id,
                rubric.title,
                "ERROR",
                "MiMo judge requested, but XIAOMI_API_KEY / XIAOMI_BASE_URL were not found.",
                0.0,
                expected,
            )
        use_mimo = True
    elif judge_mode == "hermes":
        if not hermes_bin:
            return JudgeOutcome(
                rubric.rubric_id,
                rubric.title,
                "ERROR",
                "Hermes judge requested, but 'hermes' executable was not found on PATH.",
                0.0,
                expected,
            )
        use_hermes = True
    else:  # auto
        if api_key and base_url:
            use_mimo = True
        elif hermes_bin:
            use_hermes = True
        else:
            return JudgeOutcome(
                rubric.rubric_id,
                rubric.title,
                "ERROR",
                "No judge backend available (neither XIAOMI_API_KEY/XIAOMI_BASE_URL nor hermes CLI found).",
                0.0,
                expected,
            )

    last_err = ""
    for attempt in range(2):
        try:
            if use_mimo:
                raw = _call_mimo_api(api_key or "", base_url or "", model, system_prompt, user_prompt, timeout)
            else:
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                raw = _call_hermes_cli(hermes_bin or "hermes", full_prompt, timeout)
            parsed = _extract_json_object(raw)
            elapsed = round(time.time() - t0, 2)
            return JudgeOutcome(
                rubric_id=rubric.rubric_id,
                rubric_title=rubric.title,
                verdict=parsed["verdict"],
                reasoning=parsed["reasoning"],
                elapsed_s=elapsed,
                expected_verdict=expected,
            )
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code} from judge API"
            try:
                body_snip = exc.read().decode("utf-8", "replace")[:160]
                last_err = f"{last_err}: {body_snip}"
            except Exception:
                pass
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {str(exc)[:220]}"
        if attempt == 0:
            time.sleep(0.5)

    elapsed = round(time.time() - t0, 2)
    return JudgeOutcome(
        rubric_id=rubric.rubric_id,
        rubric_title=rubric.title,
        verdict="ERROR",
        reasoning=f"Judge call failed after retry ({last_err}).",
        elapsed_s=elapsed,
        expected_verdict=expected,
    )


def _clean_text(text: str) -> str:
    """Ensure authored/scorecard prose contains zero em or en dashes."""
    return text.replace(EM_DASH, " - ").replace(EN_DASH, "-").replace("  ", " ").strip()


def format_sanity_scorecard(
    results: List[Tuple[ParsedReport, List[JudgeOutcome]]],
    base_dir: Path,
    backend_label: str,
) -> Tuple[str, int, int]:
    lines: List[str] = []
    total_checks = 0
    matched_checks = 0

    lines.append("LEVEL 2 RUBRIC SANITY TEST (Checking the AI Judges Against Known Pass/Fail Samples)")
    lines.append("=" * 86)
    lines.append(f"Judge backend: {backend_label}")
    lines.append("")

    for report, outcomes in results:
        try:
            rel = report.path.relative_to(base_dir)
        except ValueError:
            rel = report.path
        lines.append(f"{rel}")
        for out in outcomes:
            total_checks += 1
            matched = out.matched_expectation is True
            if matched:
                matched_checks += 1
            tag = "MATCH" if matched else "MISMATCH"
            exp = out.expected_verdict or "N/A"
            reason = _clean_text(out.reasoning)
            lines.append(
                f"  - [{out.verdict:<5} | expected {exp:<4} -> {tag}] {out.rubric_id}: {reason}"
            )
        lines.append("")

    lines.append("-" * 86)
    lines.append(f"Sanity test result: {matched_checks} of {total_checks} rubric judgements matched expectations.")
    if matched_checks == total_checks and total_checks > 0:
        lines.append("Verdict: All Level 2 judges behaved accurately on the clean and targeted failing samples.")
    else:
        lines.append("Verdict: One or more judges did not match expectations. Inspect reasons above before trusting scores.")
    return "\n".join(lines), matched_checks, total_checks


def format_observed_scorecard(
    results: List[Tuple[ParsedReport, List[JudgeOutcome]]],
    base_dir: Path,
    backend_label: str,
) -> Tuple[str, int, int, int, int]:
    lines: List[str] = []
    total_reports = len(results)
    passed_reports = 0
    total_checks = 0
    passed_checks = 0

    lines.append("LEVEL 2 AI RUBRIC SCORECARD (Narrow Judgement Checks)")
    lines.append("=" * 78)
    lines.append(f"Judge backend: {backend_label}")
    lines.append("Checks what plain Python cannot verify: distinct personas, honest score spread,")
    lines.append("and themes/takeaways grounded in what the panel actually said and scored.")
    lines.append("")

    for report, outcomes in results:
        try:
            rel = report.path.relative_to(base_dir)
        except ValueError:
            rel = report.path
        report_ok = bool(outcomes) and all(o.verdict == "PASS" for o in outcomes)
        if report_ok:
            passed_reports += 1
        badge = "PASS" if report_ok else "FAIL"
        lines.append(f"[{badge}] {rel}")
        for out in outcomes:
            total_checks += 1
            if out.verdict == "PASS":
                passed_checks += 1
            reason = _clean_text(out.reasoning)
            lines.append(f"  - {out.verdict:<5} | {out.rubric_id} ({out.rubric_title}): {reason}")
        lines.append("")

    lines.append("-" * 78)
    lines.append(f"Overall: {passed_reports} of {total_reports} real report(s) passed all Level 2 rubric checks.")
    lines.append(f"Rubric checks passed: {passed_checks} of {total_checks} individual rubric judgement(s) passed.")
    lines.append("Note: Level 2 catches cloned buyers, uniform cheerleading, and ungrounded themes.")
    lines.append("      Repeated-run consistency and human calibration belong in Level 3.")
    return "\n".join(lines), passed_reports, total_reports, passed_checks, total_checks


def _build_plain_english_l2_summary(
    results: List[Tuple[ParsedReport, List[JudgeOutcome]]],
    passed_reports: int,
    total_reports: int,
    passed_checks: int,
    total_checks: int,
    backend_label: str,
) -> List[str]:
    lines = [
        "## Plain-English Summary",
        "",
        f"- **Real reports checked:** {total_reports} generated report(s) in `evals/traces/observed/`.",
        f"- **Real reports passing every Level 2 rubric:** {passed_reports} of {total_reports}.",
        f"- **Individual rubric checks passed:** {passed_checks} of {total_checks} (judged via `{backend_label}`).",
    ]
    failing = [(r, [o for o in outs if o.verdict != "PASS"]) for r, outs in results if any(o.verdict != "PASS" for o in outs)]
    if not failing:
        lines.append("- **Real issues found:** None. All 3 generated reports passed distinct personas, honest score spread, and grounded themes.")
    else:
        lines.append("- **Real issues caught in the observed reports:**")
        for rep, fails in failing:
            for f in fails:
                lines.append(f"  - `{rep.path.name}` on `{f.rubric_id}`: {_clean_text(f.reasoning)}")
    lines.extend([
        "- **What Level 2 does not check yet:** Whether repeated runs of the same brief stay consistent, and how closely the AI judge matches human reviewers. Those checks belong in Level 3.",
        "",
        "## Detailed Scorecard",
        "",
    ])
    return lines


def _resolve_targets(target_args: List[str], default_dir: Path, briefs: Dict[str, dict]) -> Tuple[List[ParsedReport], List[str]]:
    reports: List[ParsedReport] = []
    missing: List[str] = []
    if not target_args:
        if default_dir.exists():
            for md in sorted(default_dir.glob("*.md")):
                reports.append(load_report(md, briefs))
        return reports, missing

    for raw in target_args:
        p = Path(raw)
        if not p.exists():
            p = Path.cwd() / raw
        if p.is_dir():
            for md in sorted(p.glob("*.md")):
                reports.append(load_report(md, briefs))
        elif p.is_file():
            reports.append(load_report(p, briefs))
        else:
            missing.append(raw)
    return reports, missing


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 2 (narrow AI rubric) checks on persona Markdown reports."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Optional Markdown report file(s) or folder(s). Defaults to evals/traces/observed/ (or level2_samples/ with --sanity).",
    )
    parser.add_argument(
        "--sanity",
        action="store_true",
        help="Run rubric sanity test on evals/traces/level2_samples/ and verify expected PASS/FAIL verdicts.",
    )
    parser.add_argument(
        "--rubrics-dir",
        default=str(DEFAULT_RUBRICS_DIR),
        help="Directory containing Level 2 rubric .md files.",
    )
    parser.add_argument(
        "--rubric",
        action="append",
        dest="rubrics",
        help="Optional rubric ID to run (may be repeated, e.g. --rubric distinct-personas).",
    )
    parser.add_argument(
        "--judge",
        choices=("auto", "mimo", "hermes"),
        default="auto",
        help="Judge backend: auto (MiMo API with Hermes fallback), mimo, or hermes.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name for MiMo API judge (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=90,
        help="Per-judge-call timeout in seconds (default: 90).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Parallel judge calls (default: 4).",
    )
    parser.add_argument(
        "--save",
        metavar="PATH",
        help="Optional path to save the plain-English scorecard as Markdown (for example evals/results/level2_baseline.md).",
    )
    args = parser.parse_args()

    rubrics_dir = Path(args.rubrics_dir)
    rubrics = load_rubrics(rubrics_dir, args.rubrics)
    if not rubrics:
        print(f"No rubrics found in {rubrics_dir}.", file=sys.stderr)
        return 1

    briefs = load_briefs(DEFAULT_CASES_FILE)
    default_dir = DEFAULT_SAMPLES_DIR if args.sanity else DEFAULT_OBSERVED_DIR
    reports, missing = _resolve_targets(args.targets, default_dir, briefs)
    for raw in missing:
        print(f"File or folder not found: {raw}", file=sys.stderr)
    if not reports:
        print("No Markdown reports found to evaluate.", file=sys.stderr)
        return 1

    mimo_creds = _get_mimo_credentials()
    hermes_bin = _find_hermes_bin()
    if args.judge == "hermes" or (args.judge == "auto" and not (mimo_creds[0] and mimo_creds[1])):
        backend_label = "hermes chat --oneshot -Q" if hermes_bin else "unavailable"
    else:
        backend_label = f"{args.model} via Xiaomi/MiMo API" if (mimo_creds[0] and mimo_creds[1]) else "unavailable"

    base_dir = EVALS_DIR.parent
    jobs: List[Tuple[int, int, Rubric, ParsedReport]] = []
    for r_idx, rep in enumerate(reports):
        for rub_idx, rub in enumerate(rubrics):
            jobs.append((r_idx, rub_idx, rub, rep))

    matrix: Dict[Tuple[int, int], JudgeOutcome] = {}
    max_workers = max(1, min(args.workers, len(jobs)))
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        future_map = {
            ex.submit(judge_one, rub, rep, args.judge, args.model, args.timeout, mimo_creds, hermes_bin): (r_idx, rub_idx)
            for r_idx, rub_idx, rub, rep in jobs
        }
        for fut, key in future_map.items():
            matrix[key] = fut.result()

    results: List[Tuple[ParsedReport, List[JudgeOutcome]]] = []
    for r_idx, rep in enumerate(reports):
        outs = [matrix[(r_idx, rub_idx)] for rub_idx in range(len(rubrics))]
        results.append((rep, outs))

    if args.sanity:
        scorecard_text, matched_checks, total_checks = format_sanity_scorecard(results, base_dir, backend_label)
        print(scorecard_text)
        if args.save:
            save_path = Path(args.save)
            if not save_path.is_absolute():
                save_path = Path.cwd() / save_path
            save_path.parent.mkdir(parents=True, exist_ok=True)
            save_path.write_text(
                "# Level 2 Rubric Sanity Test Scorecard\n\n```text\n" + scorecard_text + "\n```\n",
                encoding="utf-8",
            )
            print(f"\nSaved sanity scorecard to: {save_path}")
        return 0 if (matched_checks == total_checks and total_checks > 0 and not missing) else 1

    scorecard_text, passed_reports, total_reports, passed_checks, total_checks = format_observed_scorecard(
        results, base_dir, backend_label
    )
    print(scorecard_text)

    if args.save:
        save_path = Path(args.save)
        if not save_path.is_absolute():
            save_path = Path.cwd() / save_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        summary_lines = _build_plain_english_l2_summary(
            results, passed_reports, total_reports, passed_checks, total_checks, backend_label
        )
        md_lines = [
            "# Level 2 Eval Baseline Scorecard",
            "",
            "Generated by running `python3 evals/checks/level2_judges.py`.",
            "",
            *summary_lines,
            "```text",
            scorecard_text,
            "```",
            "",
        ]
        save_path.write_text("\n".join(md_lines), encoding="utf-8")
        print(f"\nSaved scorecard to: {save_path}")

    all_ok = (passed_reports == total_reports and not missing)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
