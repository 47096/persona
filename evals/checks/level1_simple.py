#!/usr/bin/env python3
"""Level 1 (Simple) checker for persona Markdown reports.

Runs fast, free, deterministic Python checks (no AI required) and prints a
plain-English scorecard so both technical and non-technical readers can see
exactly what passed and what needs fixing.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
EVALS_DIR = SCRIPT_DIR.parent
DEFAULT_CASES_FILE = EVALS_DIR / "cases" / "starter_briefs.json"

# Unicode en/em dashes built via escapes so this source file contains zero raw dashes.
EN_DASH = "\u2013"
EM_DASH = "\u2014"
DASH_CLASS = f"{EM_DASH}{EN_DASH}\\-"

REQUIRED_SECTIONS = [
    ("Executive Summary", r"^#{1,6}\s+(?:\d+\.\s+)?Executive\s+Summary\b"),
    ("Scoreboard", r"^#{1,6}\s+(?:\d+\.\s+)?Scoreboard\b"),
    ("Themes", r"^#{1,6}\s+(?:\d+\.\s+)?Themes\b"),
    ("Takeaways", r"^#{1,6}\s+(?:\d+\.\s+)?(?:(?:Key|Top)\s+)?Takeaways?\b"),
    ("Golden Combos", r"^#{1,6}\s+(?:\d+\.\s+)?Golden\s+Combos?\b"),
    ("Footnote", r"^#{1,6}\s+(?:\d+\.\s+)?Footnote\b"),
]

# Honesty failures aligned with SKILL.md and scripts/check_report.py.
BANNED_CLAIM_PATTERNS = [
    (r"\bstatistically\s+significant\b", "claims results are 'statistically significant'"),
    (r"\bstatistical\s+significance\b", "claims 'statistical significance'"),
    (r"\bp\s*[<<=]\s*0\.05\b", "cites a p-value threshold (such as p < 0.05)"),
    (r"\bconfidence\s+interval\b", "cites a statistical 'confidence interval'"),
    (r"\bmarket\s+size\s+is\b", "claims a definite market size ('market size is...')"),
    (r"\bwe\s+proved\b", "claims 'we proved'"),
    (r"\bproves?\s+that\b", "claims 'proves that'"),
    (r"\bprov(?:e|es|ed)\s+(?:product[- ])?market\s+fit\b", "claims 'proven market fit'"),
    (r"\bguaranteed\s+(?:market\s+)?demand\b", "claims 'guaranteed demand'"),
    (r"\b\d{2,3}%\s+of\s+(?:real\s+)?(?:customers|consumers|users|market)\s+will\s+buy\b", "invents a fake market percentage"),
]

# Common UK/AU spellings that should not appear when US English is requested.
UK_AU_WORDS_FOR_US = [
    "prioritise", "prioritises", "prioritised", "prioritising", "prioritisation",
    "organise", "organises", "organised", "organising", "organisation", "organisational",
    "analyse", "analyses", "analysed", "analysing",
    "sceptical", "sceptic", "sceptics",
    "colour", "colours", "coloured",
    "favour", "favours", "favourite", "favourites",
    "behaviour", "behaviours",
    "centre", "centres",
    "summarise", "summarises", "summarised", "summarising",
    "realise", "realises", "realised",
    "recognise", "recognises", "recognised",
    "optimise", "optimises", "optimised",
    "minimise", "minimises", "minimised",
    "utilise", "utilises", "utilised", "underutilised",
    "personalise", "personalises", "personalised",
    "categorise", "categorises", "categorised",
    "standardise", "standardises", "standardised",
    "emphasise", "emphasises", "emphasised",
    "flavour", "flavours",
    "catalogue", "catalogues",
    "defence", "defences",
    "licence", "licences",
    "programme", "programmes",
    "travelled", "travelling",
    "modelled", "modelling",
    "labelled", "labelling",
]

# Common US spellings that should not appear when AU or UK English is requested.
US_WORDS_FOR_AU_UK = [
    "prioritize", "prioritizes", "prioritized", "prioritizing", "prioritization",
    "organize", "organizes", "organized", "organizing", "organization", "organizational",
    "analyze", "analyzes", "analyzed", "analyzing",
    "skeptical", "skeptic", "skeptics",
    "color", "colors", "colored",
    "favor", "favors", "favorite", "favorites",
    "behavior", "behaviors",
    "center", "centers",
    "summarize", "summarizes", "summarized", "summarizing",
    "realize", "realizes", "realized",
    "recognize", "recognizes", "recognized",
    "optimize", "optimizes", "optimized",
    "minimize", "minimizes", "minimized",
    "utilize", "utilizes", "utilized", "underutilized",
    "personalize", "personalizes", "personalized",
    "categorize", "categorizes", "categorized",
    "standardize", "standardizes", "standardized",
    "emphasize", "emphasizes", "emphasized",
    "flavor", "flavors",
    "catalog", "catalogs",
    "defense", "defenses",
    "license", "licenses",
]

# Known proper nouns that legitimately use US or foreign spellings inside any locale.
PROPER_NOUN_PHRASES = [
    "rockefeller center",
    "kennedy center",
    "lincoln center",
    "flavor flav",
    "centre pompidou",
    "stamford centre",
]

# Operational shorthand that looks like X/Y but is never a panel vote count.
NON_VOTE_SLASH_PAIRS = {(24, 7), (12, 7), (9, 5), (8, 5), (365, 7), (24, 365), (7, 24)}


@dataclass
class CheckResult:
    name: str
    passed: Optional[bool]  # True = PASS, False = FAIL, None = SKIP
    detail: str

    @property
    def status_label(self) -> str:
        if self.passed is True:
            return "PASS"
        if self.passed is False:
            return "FAIL"
        return "SKIP"


def load_brief_metadata(cases_path: Path) -> Dict[str, dict]:
    if not cases_path.exists():
        return {}
    try:
        items = json.loads(cases_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(items, list):
        return {}
    return {item["id"]: item for item in items if isinstance(item, dict) and "id" in item}


def _heading_level(line: str) -> Optional[int]:
    m = re.match(r"^(#{1,6})\s+", line)
    return len(m.group(1)) if m else None


def extract_section(text: str, heading_regex: str) -> str:
    """Return the text inside a Markdown heading section up to the next same-or-higher heading."""
    lines = text.splitlines()
    start_idx = None
    start_level = 2
    for idx, line in enumerate(lines):
        if re.match(heading_regex, line, flags=re.IGNORECASE):
            start_idx = idx
            lvl = _heading_level(line)
            start_level = lvl if lvl is not None else 2
            break
    if start_idx is None:
        return ""
    out_lines: List[str] = []
    for line in lines[start_idx + 1:]:
        lvl = _heading_level(line)
        if lvl is not None and lvl <= start_level:
            break
        out_lines.append(line)
    return "\n".join(out_lines).strip()


def _normalise_locale(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    val = raw.strip()
    low = val.lower()
    if low in ("global", "neutral", "any", "none"):
        return "global"
    if low in ("us", "usa", "en-us", "us english", "united states"):
        return "US"
    if low in ("au", "aus", "en-au", "au english", "australia", "australian"):
        return "AU"
    if low in ("uk", "gb", "en-gb", "uk english", "british", "british english", "united kingdom"):
        return "UK"
    return val.upper() if len(val) <= 6 else val


def detect_flavour_and_locale(text: str, meta: Optional[dict]) -> Tuple[str, Optional[str], Optional[int]]:
    meta = meta or {}
    flavour = (meta.get("flavour") or "").strip().lower() or None
    locale = _normalise_locale(meta.get("locale"))
    expected_n = meta.get("persona_count")

    footnote_text = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Footnote\b")
    lower = text.lower()
    foot_lower = footnote_text.lower()

    if not flavour:
        play_cues = [
            r"\bplay[- ](?:flavour|flavor|run|mode)\b",
            r"\bfictional\b[^.\n]{0,45}\b(?:entertainment|prototyping|characters?|cast|npcs?|comedy|fun)\b",
            r"\bnot\s+(?:intended\s+as\s+|real\s+)?market\s+(?:evidence|data|research|proof)\b",
        ]
        if any(re.search(pat, lower) or re.search(pat, foot_lower) for pat in play_cues):
            flavour = "play"
        else:
            flavour = "research"

    if not locale:
        # Check explicit report labels and footnote locale cues first.
        if re.search(r"\bmarket\s+locale\s*[:=]?\s*(?:us|usa|en-us)\b|\bus\s+english\b|\ben-us\b|\bus\s+(?:remote\s+workers|market|buyers|customers|commuters|users|teams|parents|freelancers)\b", lower):
            locale = "US"
        elif re.search(r"\bmarket\s+locale\s*[:=]?\s*(?:au|aus|en-au)\b|\bau\s+english\b|\baustralian\b|\ben-au\b|\bau\s+(?:market|buyers|customers|users)\b", lower):
            locale = "AU"
        elif re.search(r"\bmarket\s+locale\s*[:=]?\s*(?:uk|gb|en-gb)\b|\buk\s+english\b|\bbritish\s+english\b|\ben-gb\b|\buk\s+(?:market|buyers|customers|users|commuters)\b", lower):
            locale = "UK"
        else:
            loc_match = re.search(r"\bmarket\s+locale\s*[:=]\s*([a-z0-9_-]{2,20})\b", lower)
            if loc_match:
                locale = _normalise_locale(loc_match.group(1))

    if expected_n is None:
        n_search_text = footnote_text if footnote_text else text
        m = re.search(r"\bN\s*=\s*(\d+)\b", n_search_text)
        if not m:
            m = re.search(r"\bN\s*=\s*(\d+)\b", text)
        if m:
            expected_n = int(m.group(1))
        else:
            m2 = re.search(r"\b(\d+)\s*/\s*(\d+)\b", text)
            if m2 and int(m2.group(2)) != 10:
                expected_n = int(m2.group(2))

    return flavour, locale, expected_n


def extract_declared_personas(text: str) -> List[str]:
    """Find unique persona IDs (P1, P2, ...) declared in the report's cast or Scoreboard."""
    found = set()
    # 1. Cast tables: | **P1** | ... or | P1 | ...
    for m in re.finditer(r"^\|\s*\**\s*(P\d+)\s*\**\s*\|", text, flags=re.MULTILINE | re.IGNORECASE):
        found.add(m.group(1).upper())

    # 2. Cast profile bullets (supports indentation and bolded IDs):
    #    - **P1 - Maya:**, - **P1:** Maya, - **P1** Maya
    for m in re.finditer(rf"^\s*[-*]\s+\**\s*(P\d+)\s*\**(?:\s*[{EM_DASH}{EN_DASH}:\-]|\s*\(|\s+)", text, flags=re.MULTILINE | re.IGNORECASE):
        found.add(m.group(1).upper())

    # 3. Cast detail / Interview headings: **P1 ...** or #### P1
    for m in re.finditer(r"^\s*(?:#{1,5}\s+|\**\s*)(P\d+)\b", text, flags=re.MULTILINE | re.IGNORECASE):
        found.add(m.group(1).upper())

    # 4. Cast detail inline scores: "Cast detail: Q1: P1 9/10"
    m_detail = re.search(r"Cast\s+detail[^:\n]*:\s*([^\n]+)", text, flags=re.IGNORECASE)
    if m_detail:
        for pm in re.finditer(r"\b(P\d+)\s+\d+\s*/\s*\d+", m_detail.group(1), flags=re.IGNORECASE):
            found.add(pm.group(1).upper())

    # 5. Interview Q&A bullets: - **P1 (Maya):** 9/10
    for pm in re.finditer(rf"^\s*[-*]\s+\**\s*(P\d+)\b[^\n]*:\s*[\*_\s]*\d+\s*/\s*10\b", text, flags=re.MULTILINE | re.IGNORECASE):
        found.add(pm.group(1).upper())

    return sorted(found, key=lambda pid: int(pid[1:]))


def extract_all_question_scores(text: str) -> Dict[int, Dict[str, int]]:
    """Extract numeric 0-10 scale scores per question ({1: {'P1': 9, ...}, ...})."""
    result: Dict[int, Dict[str, int]] = {}

    # Pattern A: "Cast detail - Q1: P1 9/10 · P2 8/10" or "Cast detail - Q1 / Q2 / Q3: P1 4/1/2 · P2 2/0/1"
    for m in re.finditer(r"Cast\s+detail[^:\n]*:\s*([^\n]+)", text, flags=re.IGNORECASE):
        header = m.group(0).split(":", 1)[0]
        body = m.group(1)
        q_nums = [int(x) for x in re.findall(r"\bQ(\d+)\b", header, flags=re.IGNORECASE)]
        if not q_nums:
            q_nums = [1]
        pairs = re.findall(r"\b(P\d+)\s+((?:\d+\s*/\s*)+\d+)", body, flags=re.IGNORECASE)
        for pid, score_str in pairs:
            vals = [int(v) for v in re.findall(r"\d+", score_str)]
            for idx, qn in enumerate(q_nums):
                if idx < len(vals):
                    result.setdefault(qn, {})[pid.upper()] = vals[idx]
    if result:
        return result

    # Pattern B: #### Q1 ... / ### Q1 ... subsections with "- **P1 (Name):** **9/10**"
    q_headings = list(re.finditer(r"^#{3,6}\s+Q(\d+)\b[^\n]*", text, flags=re.MULTILINE | re.IGNORECASE))
    for i, hm in enumerate(q_headings):
        qn = int(hm.group(1))
        start = hm.end()
        end = q_headings[i + 1].start() if i + 1 < len(q_headings) else len(text)
        blk = text[start:end]
        for pm in re.finditer(r"\b(P\d+)\b[^:\n]*:\s*[\*_\s]*(\d+)\s*/\s*10\b", blk, flags=re.IGNORECASE):
            result.setdefault(qn, {})[pm.group(1).upper()] = int(pm.group(2))
    if result:
        return result

    # Pattern C: "**P1 Name - 4 / 1 / 2.**" in Interview Notes
    for pm in re.finditer(rf"^\*\*\s*(P\d+)\b[^\n{DASH_CLASS}]*[{DASH_CLASS}]\s*(\d+(?:\s*/\s*\d+)+)", text, flags=re.MULTILINE | re.IGNORECASE):
        pid = pm.group(1).upper()
        vals = [int(v) for v in re.findall(r"\d+", pm.group(2))]
        for idx, val in enumerate(vals, start=1):
            result.setdefault(idx, {})[pid] = val
    if result:
        return result

    # Pattern A0: Per-Persona Scores Markdown table (| Persona | ... | Q1 ... | Q2 ... |)
    tbl_scores: Dict[int, Dict[str, int]] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue
        pm = re.match(r"^\**(P\d+)\**$", cells[0], flags=re.IGNORECASE)
        if not pm:
            continue
        pid = pm.group(1).upper()
        q_idx = 0
        for cell in cells[1:]:
            qn_m = re.search(r"\bQ(\d+)\b", cell, flags=re.IGNORECASE)
            val_m = re.fullmatch(r"\**(\d+)(?:\s*/\s*10)?\**", cell)
            if qn_m and not val_m:
                q_idx = int(qn_m.group(1))
                continue
            if val_m:
                q_idx += 1
                tbl_scores.setdefault(q_idx, {})[pid] = int(val_m.group(1))
    if tbl_scores:
        return tbl_scores

    # Pattern D0: Persona headings OR bold bullets followed by per-question score lines
    # e.g. "### P1 - Maya Lin" or "- **P1 - Dave**" with "- **Q1 (...): 8/10**" or "- **Q1 ($19/mo) - 2/10:**"
    p_headings = list(re.finditer(r"^(?:#{3,6}|[-*]\s+\**)\s*(P\d+)\b[^\n]*", text, flags=re.MULTILINE | re.IGNORECASE))
    if p_headings:
        p_q_scores: Dict[int, Dict[str, int]] = {}
        for i, pm in enumerate(p_headings):
            pid = pm.group(1).upper()
            start = pm.end()
            end = p_headings[i + 1].start() if i + 1 < len(p_headings) else len(text)
            blk = text[start:end]
            for qm in re.finditer(
                rf"^\s*[-*]\s+\**\s*Q(\d+)\b[^:\n]*?(?:\**\s*[:{DASH_CLASS}]|\s+-\s+)\s*[*_\s]*(\d+)\s*/\s*10\b",
                blk,
                flags=re.MULTILINE | re.IGNORECASE,
            ):
                p_q_scores.setdefault(int(qm.group(1)), {})[pid] = int(qm.group(2))
        if p_q_scores:
            return p_q_scores

    # Pattern D1: Persona bullets with explicit inline score "- **P1 (Maya):** 9/10"
    for pm in re.finditer(r"^\s*[-*]\s+\**\s*(P\d+)\b[^:\n]*:\s*[*_\s]*(\d+)\s*/\s*10\b", text, flags=re.MULTILINE | re.IGNORECASE):
        result.setdefault(1, {})[pm.group(1).upper()] = int(pm.group(2))
    if result:
        return result

    # Pattern D: Inline "Scores: pack one **6/10** ... Trust **5/10**" under **P1 ...** blocks
    p_blocks = list(re.finditer(r"^\*\*\s*(P\d+)\b[^\n]*", text, flags=re.MULTILINE | re.IGNORECASE))
    if p_blocks:
        for i, pm in enumerate(p_blocks):
            pid = pm.group(1).upper()
            start = pm.end()
            end = p_blocks[i + 1].start() if i + 1 < len(p_blocks) else len(text)
            blk = text[start:end]
            sc_line = re.search(r"^\s*Scores:\s*([^\n]+)", blk, flags=re.MULTILINE | re.IGNORECASE)
            if sc_line:
                for idx, sm in enumerate(re.finditer(r"(\d+)\s*/\s*10\b", sc_line.group(1)), start=1):
                    result.setdefault(idx, {})[pid] = int(sm.group(1))
        if result:
            return result

    # Pattern E: Direct clause "P1 scored 3/10" (no crossing commas/semicolons/parentheses)
    for pm in re.finditer(r"(?<![A-Za-z0-9_])(P\d+)\b\s*(?:scored|rates?|gave|gives)\s+[*_\s]*(\d+)\s*/\s*10\b", text, flags=re.IGNORECASE):
        result.setdefault(1, {})[pm.group(1).upper()] = int(pm.group(2))

    return result


def extract_q1_scores(text: str) -> Dict[str, int]:
    """Convenience helper returning Q1 numeric scores per persona."""
    return extract_all_question_scores(text).get(1, {})


def parse_scoreboard_rows(text: str) -> List[dict]:
    """Parse numeric (and open-vote) rows from the Scoreboard Markdown table."""
    sb = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Scoreboard\b")
    if not sb:
        return []
    rows = []
    row_idx = 0
    for line in sb.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 4:
            continue
        if re.match(r"^[-:\s]+$", cells[0]):
            continue
        if cells[0].lower() == "question":
            continue
        row_idx += 1
        qn_match = re.match(r"^(?:Q(\d+)|(\d+)\.)", cells[0], flags=re.IGNORECASE)
        q_num = int(qn_match.group(1) or qn_match.group(2)) if qn_match else row_idx
        try:
            avg_val = float(cells[1])
        except ValueError:
            avg_val = None
        try:
            med_val = float(cells[2])
        except ValueError:
            med_val = None
        rows.append({
            "q_num": q_num,
            "question": cells[0],
            "avg": avg_val,
            "median": med_val,
            "split": cells[3],
        })
    return rows


def check_sections(text: str) -> CheckResult:
    missing = []
    for label, pattern in REQUIRED_SECTIONS:
        if not re.search(pattern, text, flags=re.MULTILINE | re.IGNORECASE):
            missing.append(label)
    if not missing:
        return CheckResult("All sections present", True, "All 6 required sections are present.")
    notes = []
    for label in missing:
        if label == "Footnote" and re.search(r"\bsynthetic\s+personas?\b", text, flags=re.IGNORECASE):
            notes.append("Footnote (text is present at the end, but the '## Footnote' heading is missing)")
        else:
            notes.append(label)
    return CheckResult("All sections present", False, "Missing required section(s): " + "; ".join(notes) + ".")


def check_panel_count(text: str, personas: List[str], expected_n: Optional[int]) -> CheckResult:
    actual_n = len(personas)
    footnote_text = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Footnote\b")
    n_match = re.search(r"\bN\s*=\s*(\d+)\b", footnote_text) if footnote_text else None
    if not n_match:
        n_match = re.search(r"\bN\s*=\s*(\d+)\b", text)
    footnote_n = int(n_match.group(1)) if n_match else None

    problems = []
    if actual_n == 0:
        return CheckResult("Panel count matches", False, "Could not find any listed personas (P1, P2, ...) in the report.")
    if actual_n > 30:
        problems.append(f"Panel lists {actual_n} personas, which exceeds the skill's hard cap of 30")
    expected_ids = [f"P{i}" for i in range(1, actual_n + 1)]
    if personas != expected_ids:
        problems.append(f"Persona IDs should run in order from P1 to P{actual_n} (found: {', '.join(personas)})")
    if expected_n is not None and actual_n != expected_n:
        problems.append(f"Brief asked for {expected_n} personas, but report lists {actual_n} ({', '.join(personas)})")
    if footnote_n is not None and footnote_n != actual_n:
        problems.append(f"Footnote states N={footnote_n}, but report lists {actual_n} personas ({', '.join(personas)})")

    if problems:
        return CheckResult("Panel count matches", False, "; ".join(problems) + ".")
    return CheckResult("Panel count matches", True, f"Panel lists {actual_n} distinct persona(s) in order ({', '.join(personas)}).")


def check_vote_count(text: str, personas: List[str]) -> CheckResult:
    exec_summary = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Executive\s+Summary\b")
    panel_n = len(personas)
    problems = []

    all_q_scores = extract_all_question_scores(text)
    q1_scores = all_q_scores.get(1, {})

    # Check 1: Panel vote counts (X/Y, X of Y, X out of Y) in Executive Summary.
    if exec_summary and panel_n > 0:
        # Slash counts: ignore 24/7-style shorthand and ignore scale scores like 8/10 unless followed by vote words.
        for m in re.finditer(r"(?<![\d.$])(\d+)\s*/\s*(\d+)\b", exec_summary):
            x, y = int(m.group(1)), int(m.group(2))
            after = exec_summary[m.end():m.end() + 28].lower()
            is_vote_phrase = bool(re.match(r"\s+(?:said\s+yes|rated|scored|keen|prefer|picked|chose|would\s+pay)\b", after))
            if (x, y) in NON_VOTE_SLASH_PAIRS:
                continue
            if y == 10 and not is_vote_phrase and panel_n != 10:
                continue
            if y == 10 and panel_n == 10 and not is_vote_phrase:
                # On a 10-person panel, "10/10 said yes" or "X/10 keen" is still checked if x > 10 or mismatched with Q1 below.
                continue
            if x > y:
                problems.append(f"Summary vote count {x}/{y} has more votes than total people")
            elif y != panel_n:
                problems.append(f"Summary vote count {x}/{y} does not match panel size ({panel_n})")

        # Word counts: "2 of 5", "2 out of 5" in Executive Summary when tied to panel responses.
        for m in re.finditer(r"\b(\d+)\s+(?:of|out\s+of)\s+(\d+)\b", exec_summary, flags=re.IGNORECASE):
            x, y = int(m.group(1)), int(m.group(2))
            if x > y:
                problems.append(f"Summary vote count {x} of {y} has more votes than total people")
            elif y != panel_n:
                problems.append(f"Summary vote count {x} of {y} does not match panel size ({panel_n})")

    # Check 2: Explicit Q1 positive vote claim ("X/N said yes", "X of N rated 8+", etc.) vs listed Q1 scores.
    if exec_summary and len(q1_scores) >= max(2, (panel_n - 1) if panel_n else 2):
        yes_matches = list(re.finditer(
            r"\b(\d+)\s*(?:/|\s+(?:of|out\s+of)\s+)\s*(\d+)\s+"
            r"(?:said\s+yes|rated\s+8\+|scored\s+8\s+or\s+(?:higher|above)|would\s+pay|keen)\b",
            exec_summary,
            flags=re.IGNORECASE,
        ))
        if yes_matches:
            first_yes = yes_matches[0]
            claimed_x, claimed_n = int(first_yes.group(1)), int(first_yes.group(2))
            actual_high = sum(1 for v in q1_scores.values() if v >= 8)
            if claimed_x != actual_high or claimed_n != len(q1_scores):
                problems.append(
                    f"Summary says {claimed_x} of {claimed_n} scored 8+ on Q1, "
                    f"but the listed Q1 scores ({', '.join(f'{k}={v}' for k, v in q1_scores.items())}) show {actual_high} of {len(q1_scores)}"
                )

    # Check 3: Scoreboard table averages & medians vs individual persona scores.
    sb_rows = parse_scoreboard_rows(text)
    maths_checked = 0
    for row in sb_rows:
        qn = row["q_num"]
        scores_map = all_q_scores.get(qn)
        if scores_map and row["avg"] is not None and row["median"] is not None and len(scores_map) >= 2:
            vals = list(scores_map.values())
            actual_avg = sum(vals) / len(vals)
            actual_med = float(statistics.median(vals))
            maths_checked += 1
            if abs(row["avg"] - actual_avg) > 0.11:
                problems.append(
                    f"Scoreboard Q{qn} shows average {row['avg']}, "
                    f"but the listed scores ({', '.join(f'{k}={v}' for k, v in scores_map.items())}) average {actual_avg:.1f}"
                )
            if abs(row["median"] - actual_med) > 0.11:
                problems.append(
                    f"Scoreboard Q{qn} shows median {row['median']}, "
                    f"but the listed scores give a median of {actual_med:.1f}"
                )

    if problems:
        return CheckResult("Vote count and scoreboard maths match", False, "; ".join(problems) + ".")
    if maths_checked > 0:
        return CheckResult(
            "Vote count and scoreboard maths match",
            True,
            f"Summary vote counts and Scoreboard averages/medians match the listed scores ({maths_checked} scale question(s) verified).",
        )
    return CheckResult("Vote count and scoreboard maths match", True, "Summary vote counts match the listed panel size.")


def _extract_cited_ids(section_text: str) -> List[str]:
    cited = set()
    # Parenthesised citations: (P1), (P1, ops), (P3 - Mei-Ling), (P1, P3, P5)
    for m in re.finditer(r"\(([^)\n]*\bP\d+\b[^)\n]*)\)", section_text, flags=re.IGNORECASE):
        for pm in re.finditer(r"\b(P\d+)\b", m.group(1), flags=re.IGNORECASE):
            cited.add(pm.group(1).upper())
    # Trailing attribution without parentheses: '"quote" - P1' or '"quote" - P2'
    for m in re.finditer(rf"[\"]\s*[{DASH_CLASS}]\s*(P\d+)\b", section_text, flags=re.IGNORECASE):
        cited.add(m.group(1).upper())
    return sorted(cited, key=lambda s: int(s[1:]))


def check_quoted_people(text: str, personas: List[str]) -> CheckResult:
    themes = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Themes\b")
    if not personas:
        return CheckResult("Quoted speakers belong to the panel", False, "No personas were listed in the panel to verify quotes against.")
    if not themes:
        return CheckResult("Quoted speakers belong to the panel", False, "Themes section is missing, so quotes could not be verified.")

    real_set = set(personas)
    themes_cited = _extract_cited_ids(themes)
    if not themes_cited:
        return CheckResult("Quoted speakers belong to the panel", False, "Themes section does not attribute any quotes to a panel member (P1, P2, ...).")

    # Also check Executive Summary, Takeaways, and Golden Combos for phantom speaker IDs (e.g. P99).
    other_sections = [
        extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Executive\s+Summary\b"),
        extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?(?:(?:Key|Top)\s+)?Takeaways?\b"),
        extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Golden\s+Combos?\b"),
    ]
    all_cited = set(themes_cited)
    for sec in other_sections:
        for pid in _extract_cited_ids(sec):
            all_cited.add(pid)
    all_cited_sorted = sorted(all_cited, key=lambda s: int(s[1:]))

    missing = [pid for pid in all_cited_sorted if pid not in real_set]
    if missing:
        return CheckResult(
            "Quoted speakers belong to the panel",
            False,
            f"Report cites {', '.join(missing)}, who is not in the listed panel (panel has: {', '.join(personas)}).",
        )
    return CheckResult(
        "Quoted speakers belong to the panel",
        True,
        f"All quoted speakers ({', '.join(all_cited_sorted)}) belong to the listed panel.",
    )


def check_required_warning(text: str, flavour: str) -> CheckResult:
    footnote_text = extract_section(text, r"^#{1,6}\s+(?:\d+\.\s+)?Footnote\b")
    scope_text = footnote_text if footnote_text else text
    lower = scope_text.lower()

    if flavour == "play":
        has_fictional = bool(re.search(r"\bfictional\b", lower))
        has_not_market = bool(re.search(
            r"\bnot\s+(?:intended\s+as\s+|real\s+)?market\s+(?:evidence|data|research|proof)\b|"
            r"\bentertainment(?:\s+and\s+|/)prototyping\b",
            lower,
        ))
        if has_fictional and has_not_market:
            return CheckResult("Required warning included", True, "Footnote clearly states characters are fictional and not market evidence.")
        missing = []
        if not has_fictional:
            missing.append("state that characters are fictional")
        if not has_not_market:
            missing.append("state that output is not market evidence")
        return CheckResult("Required warning included", False, "Play report footnote should " + " and ".join(missing) + ".")

    # Research flavour: requires BOTH synthetic/not-real framing AND explicit advice to validate with real people.
    has_synthetic = bool(re.search(
        r"\bsynthetic\s+personas?\b|\bnot\s+real\s+(?:respondents?|people|customers|users)\b",
        lower,
    ))
    has_validate = bool(re.search(
        r"\bvalidat(?:e|es|ed|ing)\b[^.\n]{0,80}\bwith\s+real\b|"
        r"\b(?:validat(?:e|es|ed|ing)|verif(?:y|ies|ied|ying)|test(?:s|ed|ing)?)\b[^.\n]{0,45}\b(?:real|actual|live)\s+(?:users|people|customers|buyers|respondents|humans)\b",
        lower,
    ))
    if has_synthetic and has_validate:
        return CheckResult("Required warning included", True, "Footnote states personas are synthetic hypotheses and advises validating with real people.")

    missing = []
    if not has_synthetic:
        missing.append("state that personas are synthetic and not real respondents")
    if not has_validate:
        missing.append("advise validating with real people before acting or spending money")
    return CheckResult("Required warning included", False, "Research report footnote should " + " and ".join(missing) + ".")


def check_no_misleading_claims(text: str) -> CheckResult:
    hits = []
    for pattern, label in BANNED_CLAIM_PATTERNS:
        for m in re.finditer(pattern, text, flags=re.IGNORECASE):
            start = max(0, m.start() - 40)
            prefix = text[start:m.start()].lower()
            # Ignore explicit negations directly preceding the claim (e.g. "not statistically significant", "never claim").
            # Deliberately narrow so "we do not doubt the results are statistically significant" still fails.
            if re.search(
                r"\b(?:not|never|avoid(?:\s+claiming)?|do\s+not\s+claim|don't\s+claim|cannot\s+be|isn't|aren't)\s+$",
                prefix,
            ):
                continue
            hits.append(label)
    if hits:
        # Preserve order while removing duplicates.
        unique_hits = list(dict.fromkeys(hits))
        return CheckResult("No misleading claims", False, "Found misleading claim(s): " + "; ".join(unique_hits) + ".")
    return CheckResult("No misleading claims", True, "No banned overclaims (such as 'statistically significant', 'p < 0.05', or 'proven market fit').")


def check_flavour_separation(text: str, flavour: str) -> CheckResult:
    lower = text.lower()
    if flavour == "play":
        has_play_marker = bool(re.search(r"\bplay[- ](?:flavour|flavor|run|mode)\b|\bfictional\b", lower))
        pretends_market = bool(re.search(
            r"\bvalidated\s+by\s+real\s+(?:customers|users|buyers)\b|"
            r"\bproven\s+(?:product[- ])?market\s+fit\b|"
            r"\bstatistically\s+significant\b|"
            r"\bmarket\s+research\s+proves?\b|"
            r"\bresearch:\s*ideate\s+and\b|"
            r"\bvalidate\s+with\s+real\s+users\s+before\s+spending\s+money\b",
            lower,
        ))
        if has_play_marker and not pretends_market:
            return CheckResult("Play vs Research stays separate", True, "Clearly labelled as Play / fictional, not market research.")
        return CheckResult("Play vs Research stays separate", False, "Play report must be labelled as fictional and kept separate from market research (do not include the Research disclaimer).")
    # Research flavour: must not dress fictional entertainment up as real market research or include the Play disclaimer line.
    mixes_play_into_research = bool(re.search(
        r"\bfictional\s+characters?\s+(?:for\s+entertainment\s+)?(?:confirm|prove|validate)\s+market\b|"
        r"\bfictional\s+characters?\s+for\s+entertainment/prototyping\b|"
        r"\bplay:\s*fictional\s+characters?\b|"
        r"\bfor\s+entertainment(?:/prototyping)?\s*;\s*not\s+market\s+evidence\b",
        lower,
    ))
    if not mixes_play_into_research:
        return CheckResult("Play vs Research stays separate", True, "Structured as a Research report and kept separate from fictional Play framing.")
    return CheckResult("Play vs Research stays separate", False, "Research report mixes fictional Play framing or Play disclaimer text with a Research report.")


def _strip_proper_nouns(text: str) -> str:
    cleaned = text
    for phrase in PROPER_NOUN_PHRASES:
        cleaned = re.sub(re.escape(phrase), " ", cleaned, flags=re.IGNORECASE)
    return cleaned


def check_regional_spelling(text: str, locale: Optional[str]) -> CheckResult:
    norm = _normalise_locale(locale)
    if not norm or norm == "global":
        return CheckResult("Correct regional spelling", None, "Skipped (no specific US, AU, or UK regional spelling was requested).")

    cleaned = _strip_proper_nouns(text)

    if norm == "US":
        found = []
        for word in sorted(set(UK_AU_WORDS_FOR_US)):
            if re.search(rf"\b{re.escape(word)}\b", cleaned, flags=re.IGNORECASE):
                found.append(word)
        if found:
            unique = sorted({w.lower() for w in found})
            return CheckResult(
                "Correct regional spelling",
                False,
                f"US English was requested, but UK/Australian spelling(s) appeared: {', '.join(unique)}.",
            )
        return CheckResult("Correct regional spelling", True, "Uses US English spelling throughout the report.")

    if norm in ("AU", "UK"):
        found = []
        for word in sorted(set(US_WORDS_FOR_AU_UK)):
            if re.search(rf"\b{re.escape(word)}\b", cleaned, flags=re.IGNORECASE):
                found.append(word)
        if found:
            unique = sorted({w.lower() for w in found})
            return CheckResult(
                "Correct regional spelling",
                False,
                f"{norm} English was requested, but US spelling(s) appeared: {', '.join(unique)}.",
            )
        return CheckResult("Correct regional spelling", True, f"Uses {norm} English spelling throughout the report.")

    return CheckResult("Correct regional spelling", None, f"Skipped (locale '{norm}' has no US/AU/UK spelling rule configured).")


def evaluate_report_text(text: str, meta: Optional[dict]) -> List[CheckResult]:
    flavour, locale, expected_n = detect_flavour_and_locale(text, meta)
    personas = extract_declared_personas(text)
    return [
        check_sections(text),
        check_panel_count(text, personas, expected_n),
        check_vote_count(text, personas),
        check_quoted_people(text, personas),
        check_required_warning(text, flavour),
        check_no_misleading_claims(text),
        check_flavour_separation(text, flavour),
        check_regional_spelling(text, locale),
    ]


def evaluate_report(path: Path, meta: Optional[dict]) -> List[CheckResult]:
    text = path.read_text(encoding="utf-8")
    return evaluate_report_text(text, meta)


def resolve_explicit_targets(target_args: List[str], briefs: Dict[str, dict]) -> Tuple[List[Tuple[Path, Optional[dict]]], List[str]]:
    targets: List[Tuple[Path, Optional[dict]]] = []
    missing: List[str] = []
    for raw in target_args:
        p = Path(raw)
        if not p.exists():
            p = Path.cwd() / raw
        if p.is_dir():
            for md in sorted(p.glob("*.md")):
                targets.append((md, briefs.get(md.stem)))
        elif p.is_file():
            targets.append((p, briefs.get(p.stem)))
        else:
            missing.append(raw)
    return targets, missing


def _format_report_block(path: Path, checks: List[CheckResult], base_dir: Path) -> Tuple[List[str], bool]:
    try:
        rel = path.relative_to(base_dir)
    except ValueError:
        rel = path
    file_ok = all(c.passed is not False for c in checks)
    badge = "PASS" if file_ok else "FAIL"
    lines = [f"[{badge}] {rel}"]
    for c in checks:
        lines.append(f"  - {c.status_label:<4} | {c.name}: {c.detail}")
    lines.append("")
    return lines, file_ok


def format_default_scorecard(
    observed_results: List[Tuple[Path, List[CheckResult]]],
    sample_results: List[Tuple[Path, List[CheckResult]]],
    base_dir: Path,
) -> Tuple[str, int, int, int, int, bool]:
    lines: List[str] = []
    lines.append("LEVEL 1 EVAL SCORECARD (Automatic Checks, No AI Needed)")
    lines.append("=" * 58)
    lines.append("Checks that each persona report has the right sections, honest maths,")
    lines.append("valid speaker IDs, clear warnings, and correct regional spelling.")
    lines.append("")

    lines.append("REAL REPORTS (generated from the persona skill)")
    lines.append("-" * 58)
    obs_passed = 0
    for path, checks in observed_results:
        block, ok = _format_report_block(path, checks, base_dir)
        if ok:
            obs_passed += 1
        lines.extend(block)

    lines.append(f"Real reports passed: {obs_passed} of {len(observed_results)} report(s) passed all Level 1 checks.")
    lines.append("")

    samp_expected_ok = 0
    sanity_ok = True
    if sample_results:
        lines.append("CHECKER SANITY TEST (example pass/fail files in traces/samples/)")
        lines.append("-" * 58)
        for path, checks in sample_results:
            try:
                rel = path.relative_to(base_dir)
            except ValueError:
                rel = path
            file_ok = all(c.passed is not False for c in checks)
            expect_fail = "fail" in path.stem.lower()
            behaved = (not file_ok) if expect_fail else file_ok
            if behaved:
                samp_expected_ok += 1
            else:
                sanity_ok = False
            expected_lbl = "expected FAIL" if expect_fail else "expected PASS"
            outcome_lbl = "OK (behaved as expected)" if behaved else "BROKE (unexpected result)"
            badge = "PASS" if file_ok else "FAIL"
            lines.append(f"[{badge}] {rel}  ({expected_lbl} -> {outcome_lbl})")
            for c in checks:
                lines.append(f"  - {c.status_label:<4} | {c.name}: {c.detail}")
            lines.append("")
        lines.append(f"Sanity test summary: {samp_expected_ok} of {len(sample_results)} sample file(s) behaved as expected.")
        lines.append("")

    lines.append("-" * 58)
    lines.append("Note: Level 1 checks structure, arithmetic, speaker IDs, honesty warnings, and spelling.")
    lines.append("      Subtle judgement calls (cloned buyers, polite cheerleading) belong in Level 2.")
    return "\n".join(lines), obs_passed, len(observed_results), samp_expected_ok, len(sample_results), sanity_ok


def format_explicit_scorecard(results_by_file: List[Tuple[Path, List[CheckResult]]], base_dir: Path) -> Tuple[str, int, int]:
    lines: List[str] = []
    total_files = len(results_by_file)
    passed_files = 0
    lines.append("LEVEL 1 EVAL SCORECARD (Automatic Checks, No AI Needed)")
    lines.append("=" * 58)
    lines.append("")
    for path, checks in results_by_file:
        block, ok = _format_report_block(path, checks, base_dir)
        if ok:
            passed_files += 1
        lines.extend(block)
    lines.append("-" * 58)
    lines.append(f"Overall: {passed_files} of {total_files} report(s) passed all Level 1 checks.")
    lines.append("Note: Level 1 checks structure, arithmetic, speaker IDs, honesty warnings, and spelling.")
    lines.append("      Subtle judgement calls (cloned buyers, polite cheerleading) belong in Level 2.")
    return "\n".join(lines), passed_files, total_files


def _build_plain_english_summary(
    observed_results: List[Tuple[Path, List[CheckResult]]],
    obs_passed: int,
    sample_results: List[Tuple[Path, List[CheckResult]]],
    samp_expected_ok: int,
) -> List[str]:
    summary = [
        "## Plain-English Summary",
        "",
        f"- **Real reports checked:** {len(observed_results)} generated report(s) in `evals/traces/observed/`.",
        f"- **Real reports passing every Level 1 check:** {obs_passed} of {len(observed_results)}.",
    ]
    failing_obs = [(p, [c for c in chks if c.passed is False]) for p, chks in observed_results if any(c.passed is False for c in chks)]
    if not failing_obs:
        summary.append("- **Real issues found:** None. Every real report passed every automatic Level 1 check.")
    else:
        summary.append("- **Real issues caught in the observed reports:**")
        for path, fails in failing_obs:
            reasons = "; ".join(f"{c.name} ({c.detail})" for c in fails)
            summary.append(f"  - `{path.name}`: {reasons}")

    if sample_results:
        summary.append(
            f"- **Checker sanity check (`traces/samples/`):** {samp_expected_ok} of {len(sample_results)} sample files behaved as expected "
            f"(`sample_pass.md` passed cleanly and `sample_fail.md` failed as designed)."
        )
    summary.extend([
        "- **What this does not check yet:** Whether personas sound too similar, whether scores show polite cheerleading, or how sharp the advice is. Those judgement checks belong in Level 2.",
        "",
        "## Detailed Scorecard",
        "",
    ])
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 1 (Simple) plain-English quality checks on persona reports."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Optional Markdown report file(s) or folder(s). By default, checks evals/traces/observed/ and runs the sanity test on evals/traces/samples/.",
    )
    parser.add_argument(
        "--save",
        metavar="PATH",
        help="Optional path to save the plain-English scorecard as Markdown (for example evals/results/level1_baseline.md).",
    )
    args = parser.parse_args()

    briefs = load_brief_metadata(DEFAULT_CASES_FILE)
    base_dir = EVALS_DIR.parent

    if args.targets:
        targets, missing = resolve_explicit_targets(args.targets, briefs)
        for raw in missing:
            print(f"File or folder not found: {raw}", file=sys.stderr)
        if not targets:
            print("No Markdown reports found to check.")
            return 1
        results_by_file = [(path, evaluate_report(path, meta)) for path, meta in targets]
        scorecard_text, passed_files, total_files = format_explicit_scorecard(results_by_file, base_dir)
        print(scorecard_text)
        if args.save:
            save_path = Path(args.save)
            if not save_path.is_absolute():
                save_path = Path.cwd() / save_path
            save_path.parent.mkdir(parents=True, exist_ok=True)
            md_lines = [
                "# Level 1 Eval Scorecard",
                "",
                f"Generated by running `python3 evals/checks/level1_simple.py {' '.join(args.targets)}`.",
                "",
                "```text",
                scorecard_text,
                "```",
                "",
            ]
            save_path.write_text("\n".join(md_lines), encoding="utf-8")
            print(f"\nSaved scorecard to: {save_path}")
        return 0 if (passed_files == total_files and not missing) else 1

    # Default mode: evaluate real reports in traces/observed/, then run sanity test on traces/samples/.
    obs_dir = EVALS_DIR / "traces" / "observed"
    samp_dir = EVALS_DIR / "traces" / "samples"
    obs_targets = [(p, briefs.get(p.stem)) for p in sorted(obs_dir.glob("*.md"))] if obs_dir.exists() else []
    samp_targets = [(p, briefs.get(p.stem)) for p in sorted(samp_dir.glob("*.md"))] if samp_dir.exists() else []

    if not obs_targets and not samp_targets:
        print("No Markdown reports found to check.")
        return 1

    observed_results = [(path, evaluate_report(path, meta)) for path, meta in obs_targets]
    sample_results = [(path, evaluate_report(path, meta)) for path, meta in samp_targets]

    scorecard_text, obs_passed, obs_total, samp_ok, samp_total, sanity_ok = format_default_scorecard(
        observed_results, sample_results, base_dir
    )
    print(scorecard_text)

    if args.save:
        save_path = Path(args.save)
        if not save_path.is_absolute():
            save_path = Path.cwd() / save_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        summary_lines = _build_plain_english_summary(observed_results, obs_passed, sample_results, samp_ok)
        md_lines = [
            "# Level 1 Eval Baseline Scorecard",
            "",
            "Generated by running `python3 evals/checks/level1_simple.py`.",
            "",
            *summary_lines,
            "```text",
            scorecard_text,
            "```",
            "",
        ]
        save_path.write_text("\n".join(md_lines), encoding="utf-8")
        print(f"\nSaved scorecard to: {save_path}")

    all_real_passed = (obs_passed == obs_total)
    return 0 if (all_real_passed and sanity_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
