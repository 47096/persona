# AI Evaluation Guide (`persona`)

## What this is (in plain English)

This folder is a simple quality checklist for the `persona` skill.

Whenever `persona` generates a panel of fictional buyers or characters and writes a report, we want to know: **is the report complete, internally consistent, honest about its limits, and actually following what the user asked?**

Think of it like an editorial and arithmetic check on a written report. It verifies that nothing important is missing, the numbers add up, every quote belongs to a real member of the listed panel, and the report does not overclaim what a synthetic panel can tell you.

---

## How to run Level 1 right now

Open Terminal in the `persona` folder and run:

```bash
python3 evals/checks/level1_simple.py
```

By default, this does two clear things and reports them separately:

1. **Checks the 3 real reports** in `traces/observed/` (generated from `cases/starter_briefs.json`) and tells you how many passed every rule.
2. **Runs a quick sanity test** on the 2 example files in `traces/samples/` (`sample_pass.md` must pass, and `sample_fail.md` must fail as designed). Keeping this separate means the intentionally broken example file never distorts the real pass score.

To check a specific report or folder:

```bash
python3 evals/checks/level1_simple.py evals/traces/observed/03_camping_filter_play.md
```

To save a plain-English Markdown scorecard (for example, to track a baseline before and after editing `SKILL.md`):

```bash
python3 evals/checks/level1_simple.py --save evals/results/level1_baseline.md
```

The script prints a plain-English scorecard in Terminal and finishes cleanly when every checked real report passes and the sample sanity test behaves as expected. If any real report fails a rule (or the sanity test breaks), it returns a failure signal so automated scripts can catch problems right away.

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

## What Level 1 catches vs what it misses

| Level 1 catches | Level 1 cannot catch (planned for Level 2 & 3) |
|---|---|
| Missing headings or missing disclaimers | Buyers who are identical clones with different names |
| Wrong vote tallies or wrong Scoreboard averages/medians | Overly polite cheerleading where everyone scores 9/10 |
| Quotes attributed to speakers not in the panel | Weak or generic takeaways that still look neatly formatted |
| Banned phrases like "statistically significant" or `p < 0.05` | Whether reports stay consistent across repeated runs |
| Wrong regional spelling in US, AU, or UK briefs | Whether an automated grader agrees with a human reader |

---

## Proven Before vs After Result

Running Level 1 on the original 3 observed reports immediately caught 2 real defects in `SKILL.md`: a missing `## Footnote` heading in the Australian pricing report and UK/Australian spellings inside a US-English calendar report (**1 of 3 passed**).

After fixing those rules in `SKILL.md` and regenerating all 3 reports from the exact same briefs, all **3 of 3 real reports passed every Level 1 check** (and **2 of 2** checker sanity tests behaved as expected). See `results/before_vs_after.md` for the side-by-side summary, and `traces/before_fix/` for the original failing outputs preserved as proof.

---

## Folder layout

```text
evals/
  README.md                 # This plain-English guide
  cases/
    starter_briefs.json     # 3 generic everyday test briefs used to generate real reports
  checks/
    level1_simple.py        # Fast, free Level 1 checker (plain Python, no AI required)
  generate_traces.py        # Helper script to regenerate the 3 observed reports via Claude Code
  traces/
    before_fix/             # Original observed reports preserved untouched before SKILL.md fixes
    observed/               # Latest observed reports generated from starter_briefs.json
    samples/
      sample_pass.md        # Clean example report that passes every check
      sample_fail.md        # Intentionally flawed example report showing what errors look like
  results/
    level1_baseline.md      # Plain-English summary of the initial Level 1 run (before fixes)
    level1_before_fix.md    # Saved copy of the before-fix baseline scorecard
    level1_after_fix.md     # Plain-English summary of the verified after-fix Level 1 run
    before_vs_after.md      # Plain-English side-by-side summary of before vs after fixes
  rubrics/                  # Reserved for Level 2 (plain-English grading rules for AI judges)
  calibration/              # Reserved for Level 3 (human spot-checks to verify AI judges)
```

---

## Roadmap (building incrementally)

1. **Level 1 (Current, Ready):** Free, instant checks in plain Python for structure, scoreboard arithmetic, speaker IDs, disclaimers, and regional spelling.
2. **Level 2 (Next: Narrow AI rubric checks):** Short plain-English grading rules in `rubrics/` targeting the gaps code cannot verify: distinct personas (no cosmetic clones), honest score spread (no uniform cheerleading), and themes grounded in the actual quotes.
3. **Level 3 (Later: Full confidence check):** Running briefs multiple times for repeatability and checking that automated grades agree with human judgement in `calibration/`.
