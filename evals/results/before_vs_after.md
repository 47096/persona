# Before vs After: Fixing Real Level 1 and Level 2 Defects in `persona`

This comparison uses the **exact same 3 generic test briefs** in `evals/cases/starter_briefs.json` before and after updating `SKILL.md`.

## Plain-English Comparison (Level 1 and Level 2)

| Measure | Before Fixes | After Final Fix |
|---|---|---|
| **Level 1: Real reports passing all 8 checks** | **1 of 3** (`level1_before_fix.md`) | **3 of 3** (`level1_after_l2_fix.md`) |
| **Level 1: Checker sanity test (`traces/samples/`)** | **2 of 2 behaved as expected** | **2 of 2 behaved as expected** |
| **Level 2: Real reports passing all 3 AI rubrics** | **2 of 3** (`level2_before_fix.md`, 8 of 9 checks) | **3 of 3** (`level2_after_fix.md`, **9 of 9** checks) |
| **Level 2: Rubric sanity test (`traces/level2_samples/`)** | **12 of 12 matched expectations** | **12 of 12 matched expectations** |
| **Built-in `scripts/check_report.py`** | 2 of 3 passed initially (`01` missing `## Footnote`) | **3 of 3 passed** (0 errors, 0 warnings) |

### Per-Report Breakdown

| Report | Level 1 Before -> After | Level 2 Before -> After |
|---|---|---|
| `01_fitness_pricing_au.md` (Research, AU English, 5 personas) | **FAIL** (missing `## Footnote` heading) -> **PASS** | **FAIL** (`grounded-themes` contradictions) -> **PASS** (all 3 rubrics) |
| `02_calendar_features_us.md` (Research, US English, 4 personas) | **FAIL** (UK/AU spellings in US report) -> **PASS** | **PASS** -> **PASS** (all 3 rubrics) |
| `03_camping_filter_play.md` (Play flavour, global, 3 personas) | **PASS** -> **PASS** | **PASS** -> **PASS** (all 3 rubrics) |

## What Changed in `SKILL.md`

### Round 1 (Level 1 Defects)

1. **Guaranteed the literal `## Footnote` heading:** Added an explicit rule in `Important`, `Step 4 (REPORT)`, and `Troubleshooting` so `## Footnote` always appears verbatim on its own line above the italicised disclaimer, even if a `---` divider is placed above it.
2. **Made regional spelling strictly locale-aware:** Clarified that US-English (`en-US` / US locale) briefs must use US spellings throughout the entire report (including quotes, takeaways, and the Footnote), replaced the hardcoded `prioritise` in the Footnote template with `[prioritise (en-GB/en-AU) | prioritize (en-US)]`, and added a troubleshooting rule for mixed spellings.
3. **Explicitly included `## The Cast` in the report template:** Added `## The Cast` to `Step 4 (REPORT)` so every generated report lists `P1`..`Pn` cleanly and every quoted speaker is traceable to the panel.

### Round 2 (Level 2 Grounding & Count-Consistency Defects)

After Level 1 passed 3 of 3, Level 2 caught four real cross-section contradictions inside `01_fitness_pricing_au.md` (a score range labelled "3 or below" when including a `4`; an inconsistent `3/5` free-substitute count; naming the wrong persona as highest scorer; and turning a conditional answer into an immediate "no").

4. **Strict grounding, count, and superlative rules:** Added an explicit rule in `Important`, a three-point silent grounding self-check after the report template in `Step 4 (REPORT)` (exact threshold labels, exact `X/N` counts summed from listed per-persona scores, and exact superlatives and verbatim grounding across Executive Summary, Scoreboard, Themes, Takeaways, Golden Combos, and Summary), and a matching row in `Troubleshooting`.

## Evidence Preserved Untouched

- **Level 1 Before:** `evals/results/level1_before_fix.md` and `evals/traces/before_fix/`
- **Level 1 After L1 Fix:** `evals/results/level1_after_fix.md`
- **Level 2 Before:** `evals/results/level2_before_fix.md` and `evals/traces/level2_before_fix/`
- **Latest Verified After Both Fixes:** `evals/results/level1_after_l2_fix.md`, `evals/results/level2_after_fix.md`, and `evals/traces/observed/`

## Level 3 Results (Multi-Run Consistency & Automated AI Judge Verification)

- **Multi-run repeatability (`evals/results/level3_consistency.md`):** Across 9 fresh generated reports (3 runs x 3 briefs), **7 of 9** passed both Level 1 and Level 2 (`77.8%`; Level 1 `8 of 9` / `88.9%`, Level 2 `25 of 27` / `92.6%`). `03_camping_filter_play.md` passed **3 of 3** (`pass^3`), while two specific cross-run wording/count slips were caught in `01_fitness_pricing_au` (Run 1) and `02_calendar_features_us` (Run 3).
- **Cross-model AI judge verification (`evals/results/level3_deepseek_vs_mimo.md`):** Independent blind review by DeepSeek matched MiMo (`mimo-v2.6-pro`) on **24 of 24 (100.0%)** checks across 8 balanced generic reports (`18 of 18` clean PASSes and `6 of 6` deliberate FAILs, `0` disagreements; saved in `evals/calibration/deepseek_labels.csv`).
- **Human calibration status:** Manual human review was skipped in favour of automated AI grading; `evals/calibration/human_labels.csv` is kept blank as an optional future check.
