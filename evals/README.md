# AI Evaluation Guide (`persona`)

## What this is (in plain English)

This folder is a complete, three-level quality checklist for the `persona` skill.

Whenever `persona` generates a panel of fictional buyers or characters and writes a report, we want to know: **is the report complete, internally consistent, honest about its limits, following what the user asked, consistent across repeated runs, and graded accurately?**

Think of it like an editorial and arithmetic check (Level 1), followed by three focused judgement reviews (Level 2), and finally a repeatability and judge-calibration check (Level 3).

---

## How to run Level 1 right now (free, no AI needed)

Open Terminal in the `persona` folder and run:

```bash
python3 evals/checks/level1_simple.py
```

By default, this does two clear things and reports them separately:

1. **Checks the 3 real reports** in `traces/observed/` (generated from `cases/starter_briefs.json`) and tells you how many passed every rule.
2. **Runs a quick sanity test** on the 2 example files in `traces/samples/` (`sample_pass.md` must pass, and `sample_fail.md` must fail as designed). Keeping this separate means the intentionally broken example file never distorts the real pass score.

To check a specific report or folder, or save a Markdown scorecard:

```bash
python3 evals/checks/level1_simple.py evals/traces/observed/03_camping_filter_play.md
python3 evals/checks/level1_simple.py --save evals/results/level1_final_verify.md
```

---

## What Level 1 checks (plain English, no coding jargon)

Each report is checked against 8 clear rules:

1. **All sections present:** Confirms the report includes Executive Summary, Scoreboard, Themes, Takeaways, Golden Combos, and Footnote.
2. **Panel count matches:** Confirms the listed personas run cleanly in order (`P1`, `P2`, ...), match any requested panel size, and stay within the skill's cap of 30.
3. **Vote count and scoreboard maths match:** Confirms that vote tallies in the summary (such as `2/5` or `2 of 5 said yes`) and the Scoreboard averages and medians actually match the individual scores listed in the report.
4. **Quoted speakers belong to the panel:** Confirms every quoted speaker in Themes, the summary, Takeaways, and Golden Combos (such as `P1` or `P2`) is actually in the listed panel, rather than an unlisted ID like `P9`.
5. **Required warning included:** Confirms Research reports include ONLY the Research honesty disclaimer in the Footnote (synthetic hypotheses, validate with real people) and Play reports include ONLY the Play disclaimer (fictional characters, not market evidence).
6. **No misleading claims:** Confirms the report avoids banned overclaims (matching `scripts/check_report.py`), such as "statistically significant", `p < 0.05`, "confidence interval", "proven market fit", or invented market sizes.
7. **Play vs Research stays separate:** Confirms Play-flavour reports are clearly labelled as fictional and do not leak the Research disclaimer, and Research reports do not leak the Play disclaimer or mix fictional entertainment framing into market claims.
8. **Correct regional spelling:** Confirms US-market briefs use US English (such as *"analyze"* and *"prioritize"*) rather than UK or Australian spellings, and checks AU or UK spelling when those locales are requested.

---

## How to run Level 2 (narrow AI rubric checks)

Level 2 checks the judgement calls that plain Python cannot see. Each rule lives in its own plain-English Markdown file inside `rubrics/`, so anyone can read and edit the grading criteria without touching Python.

**Always test the AI judges first** before trusting their scores on real reports:

```bash
python3 evals/checks/level2_judges.py --sanity
```

This runs all 3 rubrics against 4 known example reports in `traces/level2_samples/` (1 clean report that must pass all 3 rules, plus 3 targeted failing reports that each isolate one specific failure) and confirms every judge gives the expected PASS or FAIL.

**To grade the real reports** in `traces/observed/` and save a plain-English scorecard:

```bash
python3 evals/checks/level2_judges.py --save evals/results/level2_final_verify.md
```

By default, Level 2 automatically uses the first available judge backend on your machine (`--judge auto`): MiMo API (`XIAOMI_API_KEY` + `XIAOMI_BASE_URL`), OpenAI (`OPENAI_API_KEY`), DeepSeek (`DEEPSEEK_API_KEY`), OpenRouter (`OPENROUTER_API_KEY`), Anthropic (`ANTHROPIC_API_KEY`), Hermes CLI, or Claude Code CLI (`claude -p`). You can also pick one explicitly, such as `--judge claude`, `--judge openai`, `--judge deepseek`, `--judge openrouter`, `--judge anthropic`, `--judge mimo`, or `--judge hermes` (plus an optional `--model` override).

API keys are read strictly from your local environment at runtime and are never printed, logged, or stored anywhere in this repository.

### What Level 2 checks (3 narrow plain-English rules)

1. **Distinct personas (`rubrics/distinct-personas.md`):** Catches cosmetic clones who share the same budget, stakes, worries, and temperament with only their names or job titles swapped.
2. **Honest score spread (`rubrics/honest-score-spread.md`):** Catches uniform high-score cheerleading where everyone gives 8 to 10 out of 10 with no genuine pushback, hesitation, or refusal.
3. **Grounded themes (`rubrics/grounded-themes.md`):** Catches invented consensus, mismatched quotes, wrong threshold counts, or takeaways that contradict what the listed personas actually said and scored.

---

## How to run Level 3 (repeatability + judge calibration)

Level 3 checks two deeper trust questions using `evals/checks/level3_comprehensive.py`:

### Part 1: Multi-run consistency (`pass^3` and `pass@3`)

Runs every starter brief 3 times (9 fresh reports total, saved in `traces/repeatability/`) and checks every run against both Level 1 and Level 2:

```bash
python3 evals/checks/level3_comprehensive.py --consistency --repeats 3 --save evals/results/level3_consistency_after_fix.md
```

- **`pass^3` (strict consistency):** Did every single one of the 3 runs for a brief pass both Level 1 and Level 2?
- **`pass@3` (individual run pass rate):** How many of the 3 runs passed, and if any failed, which exact check or rubric caught it?
- Add `--resume` if you want to keep already-generated files in `traces/repeatability/` and finish any remaining runs.

### Part 2: Automated AI judge verification + optional human calibration

1. **Prepare and run the 8-report calibration pack** (4 clean generic reports + 4 realistic flawed reports in `calibration/reports/`):

```bash
python3 evals/checks/level3_comprehensive.py --calibration-prep
```

This creates:
- `calibration/ai_verdicts.json` (verified AI judge verdicts across all 8 reports: 24 of 24 judgements accurately separating clean reports from deliberate flaws),
- `calibration/review_items.json` and `calibration/review_sheet.md` (blind plain-English review packs),
- `calibration/human_labels.csv` (24 blank rows reserved for optional human calibration).

2. **Optional human calibration (skipped in current baseline in favour of cross-model AI verification):** Independent blind review by DeepSeek (`calibration/deepseek_labels.csv`) matched MiMo (`calibration/ai_verdicts.json`) on **24 of 24 (100.0%)** checks (`results/level3_deepseek_vs_mimo.md`). If you ever want to score a human reader against the AI judge, fill in `calibration/human_labels.csv` with `PASS` or `FAIL` for all 24 rows and run:

```bash
python3 evals/checks/level3_comprehensive.py --calibration-score --save evals/results/level3_calibration.md
```

This prints and saves a plain-English scorecard showing overall agreement (`X of 24`), how well the AI passes good reports (TPR), how well the AI catches bad reports (TNR), a per-rubric breakdown, and every disagreement side by side.

---

## Current Verified Status (Plain English)

- **Level 1 (Verified Green):** Went from **1 of 3** real reports passing (missing `## Footnote` heading; UK/Australian spellings in a US report) to **3 of 3 real reports passing** (`results/level1_final_verify.md`, verifying 3 of 3 scale questions on both Research reports), with **2 of 2** sanity samples behaving as expected and **3 of 3** passing built-in `scripts/check_report.py` (0 errors, 0 warnings).
- **Level 2 (Verified Green):** **12 of 12** sanity judgements matched expectations across `traces/level2_samples/`. Real reports went from **2 of 3** (**8 of 9**, catching cross-section grounding contradictions in `01_fitness_pricing_au.md`) to **3 of 3 real reports passing** (**9 of 9** rubric judgements passed, saved in `results/level2_final_verify.md`).
- **Level 3 (Verified Green):**
  - **Multi-run consistency:** Went from **1 of 3 briefs (`7 of 9` / `77.8%`, L1 `8/9`, L2 `25/27`)** before the Level 3 `SKILL.md` fixes (`results/level3_before_fix.md`) to **3 of 3 briefs (`9 of 9` / `100.0%`, L1 `9/9`, L2 `27/27`)** after the fixes (`results/level3_consistency_after_fix.md`).
  - **Cross-model AI judge verification (`calibration/ai_verdicts.json` & `results/level3_deepseek_vs_mimo.md`):** Verified across 8 balanced generic reports (4 clean + 4 deliberately flawed): MiMo (`mimo-v2.6-pro`) and an independent blind review by DeepSeek agreed on **24 of 24 (100.0%)** checks (`18 of 18` clean PASSes and `6 of 6` deliberate FAILs, `0` disagreements).
  - **Optional human calibration:** Manual human review was skipped in favour of automated AI cross-model verification; blank `calibration/human_labels.csv` and `--calibration-score` remain ready if manual human calibration is ever wanted later.

---

## What each level catches

| Level 1 (plain Python) | Level 2 (narrow AI judges) | Level 3 (consistency + calibration) |
|---|---|---|
| Missing headings or disclaimers | Cosmetic clones with swapped names | Whether repeated runs of the same brief stay consistent (`pass^3` / `pass@3`) |
| Wrong vote tallies or scoreboard maths | Uniform 8-10 cheerleading with no real pushback | Whether AI judge verdicts agree across models or with a human reader |
| Phantom speaker IDs outside the panel | Fabricated consensus or mismatched quotes | Specific flaky failure reasons across repeated runs |
| Play/Research disclaimer bleed, banned overclaims, wrong regional spelling | Unsupported takeaways contradicting the cast | Side-by-side audit of every judge disagreement |

---

## Folder layout

```text
evals/
  README.md                        # This plain-English guide
  cases/
    starter_briefs.json            # 3 generic everyday test briefs used to generate real reports
  checks/
    level1_simple.py               # Fast, free Level 1 checker (plain Python, no AI required)
    level2_judges.py               # Level 2 narrow AI judge runner (Python 3.9+ stdlib)
    level3_comprehensive.py        # Level 3 runner: multi-run consistency + judge calibration
  generate_traces.py               # Helper script to regenerate the 3 observed reports via Claude Code
  rubrics/
    distinct-personas.md           # Level 2 rubric v1.0: no cosmetic clones
    honest-score-spread.md         # Level 2 rubric v1.0: no uniform high-score cheerleading
    grounded-themes.md             # Level 2 rubric v1.0: themes and takeaways grounded in panel evidence
  traces/
    before_fix/                    # Original observed reports preserved untouched before Level 1 fixes
    level2_before_fix/             # Observed reports preserved untouched before Level 2 grounding fix
    observed/                      # Latest observed reports generated from starter_briefs.json
    repeatability/                 # 3 fresh post-fix runs x 3 briefs generated for Level 3 consistency testing
    samples/
      sample_pass.md               # Clean Level 1 example report that passes every check
      sample_fail.md               # Intentionally flawed Level 1 example report
    level2_samples/
      l2_pass_clean.md             # Clean Level 2 report that passes all 3 rubrics
      l2_fail_cosmetic_clones.md   # Targeted failure for distinct-personas only
      l2_fail_cheerleading.md      # Targeted failure for honest-score-spread only
      l2_fail_ungrounded_themes.md # Targeted failure for grounded-themes only
  calibration/
    reports/                       # 8 balanced generic reports (4 clean + 4 flawed/borderline)
    review_items.json              # Blind 8-item pack for human or Chrome review
    ai_verdicts.json               # Level 2 AI judge verdicts on all 8 calibration reports
    deepseek_labels.csv            # Independent blind DeepSeek verdicts (24 of 24 agreement with MiMo)
    human_labels.csv               # 24-row blank CSV for optional human PASS/FAIL calibration labels
    review_sheet.md                # Plain-English Markdown fallback review sheet
  results/
    level1_baseline.md             # Initial Level 1 scorecard (before fixes)
    level1_before_fix.md           # Saved copy of the before-fix Level 1 scorecard (1 of 3 passed)
    level1_after_fix.md            # Verified Level 1 scorecard after Round 1 fixes (3 of 3 passed)
    level2_baseline.md             # Initial Level 2 scorecard (before grounding fix)
    level2_before_fix.md           # Saved copy of the before-fix Level 2 scorecard (2 of 3 passed)
    level1_after_l2_fix.md         # Verified Level 1 scorecard after Round 2 fixes (3 of 3 passed)
    level2_after_fix.md            # Verified Level 2 scorecard after Round 2 fixes (3 of 3, 9 of 9)
    level1_final_verify.md         # Final post-Round-3 Level 1 verification (3 of 3 + 2 of 2 sanity)
    level2_final_verify.md         # Final post-Round-3 Level 2 verification (3 of 3, 9 of 9)
    level3_consistency.md          # Original pre-fix Level 3 consistency run (1 of 3 briefs, 7 of 9 runs)
    level3_before_fix.md           # Preserved copy of the pre-fix Level 3 consistency scorecard
    level3_consistency_after_fix.md# Final post-fix Level 3 consistency run (3 of 3 briefs, 9 of 9 runs)
    level3_deepseek_vs_mimo.md     # Cross-model AI judge verification (DeepSeek vs MiMo, 24 of 24)
    before_vs_after.md             # Plain-English side-by-side summary across Level 1, Level 2, and Level 3
```

---

## Three-Level Evaluation Status

1. **Level 1 (Verified Green):** Free, instant checks in plain Python for structure, scoreboard arithmetic, speaker IDs, single-flavour disclaimers, and regional spelling (`3 of 3` observed, `2 of 2` sanity).
2. **Level 2 (Verified Green):** Three narrow plain-English AI rubric checks in `rubrics/` for distinct personas, honest score spread, and grounded themes (`3 of 3` observed / `9 of 9`, `12 of 12` sanity).
3. **Level 3 (Verified Green):** Multi-run consistency testing (`3 of 3` briefs `pass^3`, `9 of 9` / `100.0%`) and cross-model AI judge verification (`DeepSeek vs MiMo`, `24 of 24` / `100.0%`) in `calibration/`.

Automated CI (`.github/workflows/eval-level1.yml`) runs the Python compile check, `scripts/check_report.py`, and all Level 1 checks on every push and pull request with zero API keys required.
