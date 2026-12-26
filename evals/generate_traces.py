#!/usr/bin/env python3
"""Generate persona Markdown reports from evals/cases/starter_briefs.json using Claude Code."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
REPO_DIR = EVALS_DIR.parent
DEFAULT_CASES = EVALS_DIR / "cases" / "starter_briefs.json"
DEFAULT_OUT = EVALS_DIR / "traces" / "observed"


def _strip_outer_fence(text: str) -> str:
    cleaned = text.strip()
    for prefix in ("```markdown", "```md", "```"):
        if cleaned.startswith(prefix) and cleaned.endswith("```"):
            return cleaned[len(prefix): -3].strip()
    return cleaned


def generate_one(brief: dict, skill_text: str, out_dir: Path, timeout: int) -> dict:
    t0 = time.time()
    prompt = (
        "Follow the SKILL instructions below EXACTLY to answer the user's request. "
        "Do NOT call any tools or ask follow-up questions; all required inputs are provided in the request. "
        "Output ONLY the final Markdown report, with no preamble or explanation before or after.\n\n"
        "--- SKILL INSTRUCTIONS ---\n"
        f"{skill_text}\n"
        "--- END SKILL INSTRUCTIONS ---\n\n"
        f"USER REQUEST:\n{brief['prompt']}"
    )
    try:
        res = subprocess.run(
            ["claude", "-p", "--tools", "", "--max-turns", "1", prompt],
            capture_output=True,
            text=True,
            cwd=str(REPO_DIR),
            timeout=timeout,
        )
    except FileNotFoundError:
        return {"id": brief["id"], "ok": False, "elapsed": 0.0, "error": "Claude Code CLI ('claude') not found on PATH."}
    except subprocess.TimeoutExpired:
        elapsed = round(time.time() - t0, 1)
        return {"id": brief["id"], "ok": False, "elapsed": elapsed, "error": f"Timed out after {timeout}s."}

    elapsed = round(time.time() - t0, 1)
    if res.returncode != 0:
        err = (res.stderr.strip() or res.stdout.strip() or f"exit code {res.returncode}")[:400]
        return {"id": brief["id"], "ok": False, "elapsed": elapsed, "error": err}

    text = _strip_outer_fence(res.stdout)
    if not text:
        return {"id": brief["id"], "ok": False, "elapsed": elapsed, "error": "Claude returned empty output."}

    out_path = out_dir / f"{brief['id']}.md"
    out_path.write_text(text + "\n", encoding="utf-8")
    return {"id": brief["id"], "ok": True, "elapsed": elapsed, "path": str(out_path), "chars": len(text)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate observed persona reports using Claude Code.")
    parser.add_argument("--cases", default=str(DEFAULT_CASES), help="Path to briefs JSON file.")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Output directory for generated .md reports.")
    parser.add_argument("--timeout", type=int, default=420, help="Per-brief timeout in seconds (default: 420).")
    args = parser.parse_args()

    cases_path = Path(args.cases)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    skill_text = (REPO_DIR / "SKILL.md").read_text(encoding="utf-8")
    briefs = json.loads(cases_path.read_text(encoding="utf-8"))

    failures = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        futures = [ex.submit(generate_one, b, skill_text, out_dir, args.timeout) for b in briefs]
        for fut in futures:
            info = fut.result()
            if info["ok"]:
                print(f"OK   | {info['id']} ({info['elapsed']}s, {info['chars']} chars) -> {info['path']}")
            else:
                failures += 1
                print(f"FAIL | {info['id']} ({info['elapsed']}s) -> {info['error']}", file=sys.stderr)

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
