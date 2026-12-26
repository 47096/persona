# AI Evaluation Guide (`persona`)

## What this is (in plain English)

This folder is a simple, step-by-step quality checklist for the `persona` skill.

Whenever `persona` generates a panel of fictional buyers or characters and writes a report, we want to know: **is the report complete, internally consistent, honest about its limits, and actually following what the user asked?**

Think of it like an editorial and arithmetic check on a written report, followed by a focused editorial review when code alone is not enough. Level 1 runs free, instant checks in plain Python; Level 2 uses three narrow AI grading rules to catch judgement problems that plain Python cannot see.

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
python3 evals/checks/level1_simple.py --save evals/results/level1_after_l2_fix.md
```

---

## What Level 1 checks (plain English, no coding jargon)

Each report is checked against 8 clear rules:

1. **All sections present:** Confirms the report includes Executive Summary, Scoreboard, Themes, Takeaways, Golden Combos, and Footnote.
2. **Panel count matches:** Confirms the listed personas run cleanly in order (`P1`, `P2`, ...), match any requested panel size, and stay within the skill's cap of 30.
3. **Vote count and scoreboard maths match:** Confirms that vote tallies in the summary (such as `2/5` or `2 of 5 said yes`) and the Scoreboard averages and medians actually match the individual scores listed in the report.
4. **Quoted speakers belong to the panel:** Confirms every quoted speaker in Themes, the summary, Takeaways, and Golden Combos (such as `P1` or `P2`) is actually in the listed panel, rather than an unlisted ID like `P9`.
5. **Required warning included:** Confirms Research reports include the honesty note in the Footnote that personas are synthetic hypotheses and advise validating with real people; Play reports state that characters are fictional and not market evidence.
6. **No misleading claims:** Confirms the report avoids banned overclaims (matching `scripts/check_report.py`), such as "statistically significant", `p < 0.05`, "confidence interval", "proven market fit", or invented market sizes.
7. **Play vs Research stays separate:** Confirms Play-flavour reports are clearly labelled as fictional rather than presented as market research, and Research reports do not mix fictional entertainment framing into market claims.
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
python3 evals/checks/level2_judges.py --save evals/results/level2_after_fix.md
```

By default, Level 2 calls the configured MiMo API (`mimo-v2.6-pro`) and automatically falls back to `hermes chat --oneshot -Q` if needed. You can also choose a backend explicitly with `--judge mimo` or `--judge hermes`.

### What Level 2 checks (3 narrow plain-English rules)

1. **Distinct personas (`rubrics/distinct-personas.md`):** Catches cosmetic clones who share the same budget, stakes, worries, and temperament with only their names or job titles swapped.
2. **Honest score spread (`rubrics/honest-score-spread.md`):** Catches uniform high-score cheerleading where everyone gives 8 to 10 out of 10 with no genuine pushback, hesitation, or refusal.
3. **Grounded themes (`rubrics/grounded-themes.md`):** Catches invented consensus, mismatched quotes, or takeaways that contradict what the listed personas actually said and scored.

---

## Current Verified Status (Plain English)

Both Level 1 and Level 2 have been used to find real defects in `SKILL.md`, fix them, and verify the fixes live on the exact same 3 starter briefs (full before-and-after summary in `results/before_vs_after.md`):

- **Level 1 (Current Status: 100% Green):** Went from **1 of 3** real reports passing (missing `## Footnote` heading; UK/Australian spellings in a US report) to **3 of 3 real reports passing** (`results/level1_after_l2_fix.md`), with **2 of 2** sanity samples behaving as expected and **3 of 3** passing built-in `scripts/check_report.py` (0 errors, 0 warnings).
- **Level 2 Sanity Test (Current Status: 100% Green):** **12 of 12** rubric judgements matched expectations across the 4 known clean and targeted failing samples in `traces/level2_samples/` (verified on both Python 3.9 and Python 3.14).
- **Level 2 Real Reports (Current Status: 100% Green):** Went from **2 of 3** real reports passing (**8 of 9** checks, catching cross-section grounding contradictions in `01_fitness_pricing_au.md`) to **3 of 3 real reports passing** (**9 of 9** rubric judgements passed, saved in `results/level2_after_fix.md`).

---

## What each level catches vs what remains for Level 3

| Level 1 catches (plain Python) | Level 2 catches (narrow AI judges) | Level 3 will catch (planned) |
|---|---|---|
| Missing headings or disclaimers | Cosmetic clones with swapped names | Whether repeated runs of the same brief stay consistent |
| Wrong vote tallies or scoreboard maths | Uniform 8-10 cheerleading with no real pushback | Whether AI judge verdicts agree with human reviewers |
| Phantom speaker IDs outside the panel | Fabricated consensus or mismatched quotes | Long-run drift after editing `SKILL.md` |
| Banned overclaims and wrong regional spelling | Unsupported takeaways contradicting the cast | |

---

## Folder layout

```text
evals/
  README.md                 # This plain-English guide
  cases/
    starter_briefs.json     # 3 generic everyday test briefs used to generate real reports
  checks/
    level1_simple.py        # Fast, free Level 1 checker (plain Python, no AI required)
    level2_judges.py        # Level 2 narrow AI judge runner (Python 3.9+ stdlib)
  generate_traces.py        # Helper script to regenerate the 3 observed reports via Claude Code
  rubrics/
    distinct-personas.md    # Level 2 rubric v1.0: no cosmetic clones
    honest-score-spread.md  # Level 2 rubric v1.0: no uniform high-score cheerleading
    grounded-themes.md      # Level 2 rubric v1.0: themes and takeaways grounded in panel evidence
  traces/
    before_fix/             # Original observed reports preserved untouched before Level 1 fixes
    level2_before_fix/      # Observed reports preserved untouched before Level 2 grounding fix
    observed/               # Latest observed reports generated from starter_briefs.json
    samples/
      sample_pass.md        # Clean Level 1 example report that passes every check
      sample_fail.md        # Intentionally flawed Level 1 example report
    level2_samples/
      l2_pass_clean.md      # Clean Level 2 report that passes all 3 rubrics
      l2_fail_cosmetic_clones.md    # Targeted failure for distinct-personas only
      l2_fail_cheerleading.md       # Targeted failure for honest-score-spread only
      l2_fail_ungrounded_themes.md  # Targeted failure for grounded-themes only
  results/
    level1_baseline.md      # Initial Level 1 scorecard (before fixes)
    level1_before_fix.md    # Saved copy of the before-fix Level 1 scorecard
    level1_after_fix.md     # Verified Level 1 scorecard after Round 1 fixes (3 of 3 passed)
    level2_baseline.md      # Initial Level 2 scorecard (before grounding fix)
    level2_before_fix.md    # Saved copy of the before-fix Level 2 scorecard (2 of 3 passed)
    level1_after_l2_fix.md  # Latest verified Level 1 scorecard after all fixes (3 of 3 passed)
    level2_after_fix.md     # Latest verified Level 2 scorecard after all fixes (3 of 3, 9 of 9)
    before_vs_after.md      # Plain-English side-by-side summary for both Level 1 and Level 2
  calibration/              # Reserved for Level 3 (human spot-checks to verify AI judges)
```

---

## Roadmap (building incrementally)

1. **Level 1 (Verified Green):** Free, instant checks in plain Python for structure, scoreboard arithmetic, speaker IDs, disclaimers, and regional spelling (**3 of 3** real reports passing, **2 of 2** sanity tests OK).
2. **Level 2 (Verified Green):** Three narrow plain-English AI rubric checks in `rubrics/` (**12 of 12** sanity checks matched; **3 of 3** real reports passing, **9 of 9** rubric judgements passed).
3. **Level 3 (Next: Repeatability + human calibration):** Running briefs multiple times for run-to-run consistency and checking that automated grades agree with human reviewers in `calibration/`.
