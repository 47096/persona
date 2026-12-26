#!/usr/bin/env python3
"""Level 2 (AI Rubric) judge runner for persona Markdown reports.

Loads narrow plain-English rubrics from evals/rubrics/*.md, evaluates reports
using a portable LLM judge backend, and prints a plain-English scorecard.

Supported judge backends (never prints, logs, or stores API keys):
  - mimo       Xiaomi/MiMo OpenAI-compatible API (XIAOMI_API_KEY + XIAOMI_BASE_URL, or ~/.hermes/.env)
  - openai     OpenAI API (OPENAI_API_KEY env var)
  - deepseek   DeepSeek API (DEEPSEEK_API_KEY env var)
  - openrouter OpenRouter API (OPENROUTER_API_KEY env var)
  - anthropic  Anthropic API (ANTHROPIC_API_KEY env var)
  - hermes     Local Hermes CLI (`hermes chat --oneshot -Q`)
  - claude     Local Claude Code CLI (`claude -p`)
  - auto       Picks the first available backend in the order above.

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
JUDGE_CHOICES = ("auto", "mimo", "openai", "deepseek", "openrouter", "anthropic", "hermes", "claude")
DEFAULT_JUDGE_MODELS: Dict[str, str] = {
    "mimo": DEFAULT_MODEL,
    "openai": "gpt-4o-mini",
    "deepseek": "deepseek-chat",
    "openrouter": "openai/gpt-4o-mini",
    "anthropic": "claude-3-5-haiku-latest",
}
OPENAI_COMPAT_ENDPOINTS: Dict[str, str] = {
    "openai": "https://api.openai.com/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "openrouter": "https://openrouter.ai/api/v1",
}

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


def _get_env_key(env_name: str) -> Optional[str]:
    val = os.environ.get(env_name, "").strip()
    return val if val else None


def _find_hermes_bin() -> Optional[str]:
    found = shutil.which("hermes")
    if found:
        return found
    candidate = Path.home() / ".hermes" / "hermes-agent" / ".hermes" / "bin" / "hermes"
    if candidate.exists():
        return str(candidate)
    return None


def _find_claude_bin() -> Optional[str]:
    found = shutil.which("claude")
    if found:
        return found
    for candidate in (Path.home() / ".local" / "bin" / "claude", Path("/opt/homebrew/bin/claude")):
        if candidate.exists():
            return str(candidate)
    return None


def _redact_secrets(text: str) -> str:
    """Defensively strip any bearer token or API key pattern from error strings."""
    redacted = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._\-]+", r"\1[REDACTED]", text)
    redacted = re.sub(r"\b(?:sk-|xai-|gsk_|pplx-)[A-Za-z0-9._\-]{8,}\b", "[REDACTED]", redacted)
    return redacted


def resolve_judge_backend(
    judge_mode: str,
    requested_model: Optional[str] = None,
) -> Tuple[str, Dict[str, str], str]:
    """Resolve judge provider, in-memory runtime credentials, and display label.

    Never prints, logs, or returns secret values inside display_label.
    """
    mimo_key, mimo_url = _get_mimo_credentials()
    hermes_bin = _find_hermes_bin()
    claude_bin = _find_claude_bin()

    available_order = ("mimo", "openai", "deepseek", "openrouter", "anthropic", "hermes", "claude")
    to_try = available_order if judge_mode == "auto" else (judge_mode,)

    for provider in to_try:
        if provider == "mimo" and mimo_key and mimo_url:
            model = requested_model or DEFAULT_JUDGE_MODELS["mimo"]
            return "mimo", {"api_key": mimo_key, "base_url": mimo_url, "model": model}, f"{model} via Xiaomi/MiMo API"
        if provider == "openai":
            key = _get_env_key("OPENAI_API_KEY")
            if key:
                base = (os.environ.get("OPENAI_BASE_URL", "").strip() or OPENAI_COMPAT_ENDPOINTS["openai"]).rstrip("/")
                model = requested_model or DEFAULT_JUDGE_MODELS["openai"]
                return "openai", {"api_key": key, "base_url": base, "model": model}, f"{model} via OpenAI-compatible API"
        if provider == "deepseek":
            key = _get_env_key("DEEPSEEK_API_KEY")
            if key:
                base = (os.environ.get("DEEPSEEK_BASE_URL", "").strip() or OPENAI_COMPAT_ENDPOINTS["deepseek"]).rstrip("/")
                model = requested_model or DEFAULT_JUDGE_MODELS["deepseek"]
                return "deepseek", {"api_key": key, "base_url": base, "model": model}, f"{model} via DeepSeek API"
        if provider == "openrouter":
            key = _get_env_key("OPENROUTER_API_KEY")
            if key:
                model = requested_model or DEFAULT_JUDGE_MODELS["openrouter"]
                return "openrouter", {"api_key": key, "base_url": OPENAI_COMPAT_ENDPOINTS["openrouter"], "model": model}, f"{model} via OpenRouter API"
        if provider == "anthropic":
            key = _get_env_key("ANTHROPIC_API_KEY")
            if key:
                base = (os.environ.get("ANTHROPIC_BASE_URL", "").strip() or "https://api.anthropic.com").rstrip("/")
                model = requested_model or DEFAULT_JUDGE_MODELS["anthropic"]
                return "anthropic", {"api_key": key, "base_url": base, "model": model}, f"{model} via Anthropic API"
        if provider == "hermes" and hermes_bin:
            return "hermes", {"bin": hermes_bin}, "hermes chat --oneshot -Q"
        if provider == "claude" and claude_bin:
            return "claude", {"bin": claude_bin}, "claude -p (Claude Code CLI)"

    if judge_mode == "auto":
        return (
            "unavailable",
            {},
            "unavailable (set OPENAI_API_KEY, ANTHROPIC_API_KEY, DEEPSEEK_API_KEY, OPENROUTER_API_KEY, or XIAOMI_API_KEY + XIAOMI_BASE_URL, or install hermes/claude CLI)",
        )
    missing_hints = {
        "mimo": "XIAOMI_API_KEY and XIAOMI_BASE_URL not set",
        "openai": "OPENAI_API_KEY not set",
        "deepseek": "DEEPSEEK_API_KEY not set",
        "openrouter": "OPENROUTER_API_KEY not set",
        "anthropic": "ANTHROPIC_API_KEY not set",
        "hermes": "hermes CLI not found on PATH",
        "claude": "claude CLI not found on PATH",
    }
    return "unavailable", {}, f"unavailable ({missing_hints.get(judge_mode, 'unknown judge backend')})"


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


def _call_openai_compat_api(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout: int,
    include_seed: bool = False,
    provider_label: str = "OpenAI-compatible",
) -> str:
    body: Dict[str, Any] = {
        "model": model,
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if include_seed:
        body["seed"] = 42
    payload = json.dumps(body).encode("utf-8")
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
        raise RuntimeError(f"{provider_label} API returned no choices.")
    content = choices[0].get("message", {}).get("content", "")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(f"{provider_label} API returned empty message content.")
    return content


def _call_mimo_api(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout: int,
) -> str:
    return _call_openai_compat_api(
        api_key=api_key,
        base_url=base_url,
        model=model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        timeout=timeout,
        include_seed=True,
        provider_label="MiMo",
    )


def _call_anthropic_api(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    timeout: int,
) -> str:
    payload = json.dumps({
        "model": model,
        "max_tokens": 512,
        "temperature": 0.0,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/v1/messages",
        data=payload,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    blocks = data.get("content") or []
    texts = [b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
    combined = "\n".join(t for t in texts if t.strip()).strip()
    if not combined:
        raise RuntimeError("Anthropic API returned empty message content.")
    return combined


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


def _call_claude_cli(claude_bin: str, full_prompt: str, timeout: int) -> str:
    res = subprocess.run(
        [claude_bin, "-p", "--tools", "", "--max-turns", "1", full_prompt],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        err = (res.stderr.strip() or res.stdout.strip() or f"exit code {res.returncode}")[:300]
        raise RuntimeError(f"Claude Code CLI judge failed: {err}")
    out = res.stdout.strip()
    if not out:
        raise RuntimeError("Claude Code CLI judge returned empty output.")
    return out


def judge_one_with_backend(
    rubric: Rubric,
    report: ParsedReport,
    resolved_provider: str,
    creds: Dict[str, str],
    unavailable_label: str,
    timeout: int,
) -> JudgeOutcome:
    system_prompt, user_prompt = _build_judge_prompt(rubric, report)
    t0 = time.time()
    expected = report.expected_verdicts.get(rubric.rubric_id)
    if resolved_provider == "unavailable":
        return JudgeOutcome(
            rubric.rubric_id,
            rubric.title,
            "ERROR",
            f"No judge backend available: {unavailable_label}.",
            0.0,
            expected,
        )

    last_err = ""
    for attempt in range(2):
        try:
            if resolved_provider in ("mimo", "openai", "deepseek", "openrouter"):
                raw = _call_openai_compat_api(
                    api_key=creds["api_key"],
                    base_url=creds["base_url"],
                    model=creds["model"],
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    timeout=timeout,
                    include_seed=(resolved_provider == "mimo"),
                    provider_label=resolved_provider,
                )
            elif resolved_provider == "anthropic":
                raw = _call_anthropic_api(
                    api_key=creds["api_key"],
                    base_url=creds["base_url"],
                    model=creds["model"],
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    timeout=timeout,
                )
            elif resolved_provider == "hermes":
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                raw = _call_hermes_cli(creds["bin"], full_prompt, timeout)
            elif resolved_provider == "claude":
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                raw = _call_claude_cli(creds["bin"], full_prompt, timeout)
            else:
                raise RuntimeError(f"Unsupported judge provider: {resolved_provider}")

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
                last_err = _redact_secrets(f"{last_err}: {body_snip}")
            except Exception:
                pass
        except Exception as exc:
            last_err = _redact_secrets(f"{type(exc).__name__}: {str(exc)[:220]}")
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


def judge_one(
    rubric: Rubric,
    report: ParsedReport,
    judge_mode: str,
    model: Optional[str],
    timeout: int,
    mimo_creds: Tuple[Optional[str], Optional[str]],
    hermes_bin: Optional[str],
) -> JudgeOutcome:
    """Backward-compatible wrapper resolving any supported judge backend."""
    resolved_provider, creds, label = resolve_judge_backend(judge_mode, model)
    return judge_one_with_backend(rubric, report, resolved_provider, creds, label, timeout)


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
    lines.append("      Repeated-run consistency and judge calibration are covered in Level 3.")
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
        lines.append(
            f"- **Real issues found:** None. All {total_reports} generated report(s) passed distinct personas, honest score spread, and grounded themes."
        )
    else:
        lines.append("- **Real issues caught in the observed reports:**")
        for rep, fails in failing:
            for f in fails:
                lines.append(f"  - `{rep.path.name}` on `{f.rubric_id}`: {_clean_text(f.reasoning)}")
    lines.extend([
        "- **Level 3 coverage:** Repeated-run consistency and cross-model/human judge calibration are covered in `evals/checks/level3_comprehensive.py`.",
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
        choices=JUDGE_CHOICES,
        default="auto",
        help="Judge backend: auto (first available), mimo, openai, deepseek, openrouter, anthropic, hermes, or claude.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help=f"Optional model override for the chosen judge backend (defaults: {', '.join(f'{k}={v}' for k, v in DEFAULT_JUDGE_MODELS.items())}).",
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

    resolved_provider, resolved_creds, backend_label = resolve_judge_backend(args.judge, args.model)

    base_dir = EVALS_DIR.parent
    jobs: List[Tuple[int, int, Rubric, ParsedReport]] = []
    for r_idx, rep in enumerate(reports):
        for rub_idx, rub in enumerate(rubrics):
            jobs.append((r_idx, rub_idx, rub, rep))

    matrix: Dict[Tuple[int, int], JudgeOutcome] = {}
    max_workers = max(1, min(args.workers, len(jobs)))
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        future_map = {
            ex.submit(
                judge_one_with_backend,
                rub,
                rep,
                resolved_provider,
                resolved_creds,
                backend_label,
                args.timeout,
            ): (r_idx, rub_idx)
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
            "# Level 2 Eval Scorecard",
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
