# Before vs After: Fixing Real Level 1, Level 2, and Level 3 Defects in `persona`

This comparison uses the **exact same 3 generic test briefs** in `evals/cases/starter_briefs.json` across every evaluation level before and after updating `SKILL.md`.

## Plain-English Comparison (Level 1, Level 2, and Level 3)

| Measure | Before Fixes | After Final Fix |
|---|---|---|
| **Level 1: Real reports passing all 8 checks** | **1 of 3** (`level1_before_fix.md`) | **3 of 3** (`level1_final_verify.md`) |
| **Level 1: Checker sanity test (`traces/samples/`)** | **2 of 2 behaved as expected** | **2 of 2 behaved as expected** |
| **Level 2: Real reports passing all 3 AI rubrics** | **2 of 3** (`level2_before_fix.md`, 8 of 9 checks) | **3 of 3** (`level2_final_verify.md`, **9 of 9** checks) |
| **Level 2: Rubric sanity test (`traces/level2_samples/`)** | **12 of 12 matched expectations** | **12 of 12 matched expectations** |
| **Built-in `scripts/check_report.py`** | 2 of 3 passed initially (`01` missing `## Footnote`) | **3 of 3 passed** (0 errors, 0 warnings) |
| **Level 3: Multi-run consistency `pass^3` (all 3 runs pass)** | **1 of 3 briefs** (`level3_before_fix.md`) | **3 of 3 briefs** (`level3_consistency_after_fix.md`) |
| **Level 3: Multi-run `pass@3` (individual runs passing both levels)** | **7 of 9** (`77.8%`; L1 `8/9`, L2 `25/27`) | **9 of 9** (`100.0%`; L1 `9/9`, L2 `27/27`) |
| **Level 3: Cross-model AI judge verification (DeepSeek vs MiMo)** | N/A | **24 of 24** (`100.0%` agreement, `level3_deepseek_vs_mimo.md`) |

### Per-Report Breakdown (Level 1 and Level 2 Observed Reports)

| Report | Level 1 Before -> After | Level 2 Before -> After |
|---|---|---|
| `01_fitness_pricing_au.md` (Research, AU English, 5 personas) | **FAIL** (missing `## Footnote` heading) -> **PASS** | **FAIL** (`grounded-themes` contradictions) -> **PASS** (all 3 rubrics) |
| `02_calendar_features_us.md` (Research, US English, 4 personas) | **FAIL** (UK/AU spellings in US report) -> **PASS** | **PASS** -> **PASS** (all 3 rubrics) |
| `03_camping_filter_play.md` (Play flavour, global, 3 personas) | **PASS** -> **PASS** | **PASS** -> **PASS** (all 3 rubrics) |

### Per-Brief Breakdown (Level 3 Multi-Run Consistency: 3 Fresh Runs x 3 Briefs)

| Brief | Level 3 Before Fixes (`level3_before_fix.md`) | Level 3 After Fixes (`level3_consistency_after_fix.md`) |
|---|---|---|
| `01_fitness_pricing_au` (Research, AU English) | **FAIL `pass^3`** (`2/3`; L1 `3/3`, L2 `8/9`; Run 1 wrote `"0/5 scored above 0/10"` while listing `P5=3`) | **PASS `pass^3`** (`3/3`; L1 `3/3`, L2 `9/9`) |
| `02_calendar_features_us` (Research, US English) | **FAIL `pass^3`** (`2/3`; L1 `2/3`, L2 `8/9`; Run 3 leaked the Play Footnote line, wrote `"4/4 rated 3 or below"` when `P4=4`, and overstated `"0/10 across the board"`) | **PASS `pass^3`** (`3/3`; L1 `3/3`, L2 `9/9`) |
| `03_camping_filter_play` (Play flavour) | **PASS `pass^3`** (`3/3`; L1 `3/3`, L2 `9/9`) | **PASS `pass^3`** (`3/3`; L1 `3/3`, L2 `9/9`) |

## What Changed in `SKILL.md`

### Round 1 (Level 1 Defects)

1. **Guaranteed the literal `## Footnote` heading:** Added an explicit rule in `Important`, `Step 4 (REPORT)`, and `Troubleshooting` so `## Footnote` always appears verbatim on its own line above the italicised disclaimer, even if a `---` divider is placed above it.
2. **Made regional spelling strictly locale-aware:** Clarified that US-English (`en-US` / US locale) briefs must use US spellings throughout the entire report (including quotes, takeaways, and the Footnote), replaced the hardcoded `prioritise` in the Footnote template with `[prioritise (en-GB/en-AU) | prioritize (en-US)]`, and added a troubleshooting rule for mixed spellings.
3. **Explicitly included `## The Cast` in the report template:** Added `## The Cast` to `Step 4 (REPORT)` so every generated report lists `P1`..`Pn` cleanly and every quoted speaker is traceable to the panel.

### Round 2 (Level 2 Grounding and Count-Consistency Defects)

After Level 1 passed 3 of 3, Level 2 caught four real cross-section contradictions inside `01_fitness_pricing_au.md` (a score range labelled "3 or below" when including a `4`; an inconsistent `3/5` free-substitute count; naming the wrong persona as highest scorer; and turning a conditional answer into an immediate "no").

4. **Strict grounding, count, and superlative rules:** Added an explicit rule in `Important`, a silent grounding self-check after the report template in `Step 4 (REPORT)`, and a matching row in `Troubleshooting`.

### Round 3 (Level 3 Multi-Run Repeatability Defects)

After single-run Level 1 and Level 2 passed 3 of 3, multi-run consistency testing uncovered two real cross-run defects in Research reports (`level3_before_fix.md`):

5. **Made Research and Play Footnote disclaimers strictly mutually exclusive:** Separated the Research and Play Footnote lines in `SKILL.md` (`Important`, `Step 4 (REPORT)` template + explicit mutual-exclusivity rule + silent check, and `Troubleshooting`) so a Research report emits ONLY the Research disclaimer line (never `"Play:"` or `"fictional characters for entertainment/prototyping"`) and a Play report emits ONLY the Play disclaimer line (never `"Research:"` or `"validate with real users before spending money"`). Also tightened Level 1 (`evals/checks/level1_simple.py`) to catch Footnote leakage in both directions and expanded score extraction for per-persona tables and Q-bullets.
6. **Eliminated zero-baseline phrasing and item-by-item threshold slips:** Added explicit rules in `SKILL.md` (`Important`, `Step 4 (REPORT)` silent grounding check, and `Troubleshooting`) prohibiting `"0/N scored above 0/10"` phrasing when any listed persona scored 1 or higher, requiring every `X/N` threshold count across every section (including Executive Summary, Scoreboard splits, Themes, Takeaways, Golden Combos, and Summary) to be verified item by item against displayed per-persona scores, forbidding `"0/10 across the board"` unless every displayed score is `0`, and prohibiting unsupported persona attributions in takeaways.

## Level 3 Cross-Model AI Judge Verification (`level3_deepseek_vs_mimo.md`)

- **Cross-model AI judge verification (`evals/results/level3_deepseek_vs_mimo.md`):** Independent blind review by DeepSeek matched MiMo (`mimo-v2.6-pro`) on **24 of 24 (100.0%)** checks across 8 balanced generic reports (`18 of 18` clean PASSes and `6 of 6` deliberate FAILs, `0` disagreements; saved in `evals/calibration/deepseek_labels.csv`).
- **Optional human calibration:** Manual human review was skipped in favour of automated AI cross-model verification; `evals/calibration/human_labels.csv` is kept blank as an optional future check.

## Evidence Preserved Untouched

- **Level 1 Before:** `evals/results/level1_before_fix.md` and `evals/traces/before_fix/`
- **Level 1 After L1 Fix:** `evals/results/level1_after_fix.md`
- **Level 2 Before:** `evals/results/level2_before_fix.md` and `evals/traces/level2_before_fix/`
- **Level 3 Before:** `evals/results/level3_before_fix.md`
- **Latest Verified Final Evidence:** `evals/results/level1_final_verify.md`, `evals/results/level2_final_verify.md`, `evals/results/level3_consistency_after_fix.md`, `evals/results/level3_deepseek_vs_mimo.md`, and `evals/traces/observed/` + `evals/traces/repeatability/`
