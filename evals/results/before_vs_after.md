# Before vs After: Fixing Real Level 1 Defects in `persona`

This comparison uses the **exact same 3 generic test briefs** in `evals/cases/starter_briefs.json` before and after updating `SKILL.md`.

## Plain-English Comparison

| Measure | Before Fix (`level1_before_fix.md`) | After Fix (`level1_after_fix.md`) |
|---|---|---|
| Real reports passing all Level 1 checks | **1 of 3** | **3 of 3** |
| `01_fitness_pricing_au.md` (Research, AU English, 5 personas) | **FAIL** (missing `## Footnote` heading) | **PASS** (all 6 sections including `## Footnote`, AU English throughout) |
| `02_calendar_features_us.md` (Research, US English, 4 personas) | **FAIL** (UK/Australian spellings in a US report: `organisational`, `prioritise`, `prioritises`, `sceptical`, `underutilised`) | **PASS** (US English throughout, including `organizational`, `skeptical`, `prioritize` in the Footnote) |
| `03_camping_filter_play.md` (Play flavour, global, 3 personas) | **PASS** | **PASS** |
| Checker sanity test (`traces/samples/`) | **2 of 2 behaved as expected** | **2 of 2 behaved as expected** |
| Built-in `scripts/check_report.py` | 2 of 3 passed (`01` failed missing `## Footnote`) | **3 of 3 passed** (0 errors, 0 warnings) |

## What Changed in `SKILL.md`

1. **Guaranteed the literal `## Footnote` heading:** Added an explicit rule in `Important`, `Step 4 (REPORT)`, and `Troubleshooting` so `## Footnote` always appears verbatim on its own line above the italicised disclaimer, even if a `---` divider is placed above it.
2. **Made regional spelling strictly locale-aware:** Clarified that US-English (`en-US` / US locale) briefs must use US spellings throughout the entire report (including quotes, takeaways, and the Footnote), replaced the hardcoded `prioritise` in the Footnote template with `[prioritise (en-GB/en-AU) | prioritize (en-US)]`, and added a troubleshooting rule for mixed spellings.
3. **Explicitly included `## The Cast` in the report template:** During the first live regeneration, `01_fitness_pricing_au.md` omitted the cast list because `Step 4 (REPORT)` did not show `## The Cast` in its Markdown template. Adding `## The Cast` to the template ensured all 3 regenerated reports list every persona (`P1`..`Pn`) cleanly so every quoted speaker is traceable to the panel.

## Evidence Preserved

- **Before-fix scorecard:** `evals/results/level1_before_fix.md`
- **Before-fix observed reports (untouched proof):** `evals/traces/before_fix/`
- **After-fix scorecard:** `evals/results/level1_after_fix.md`
- **After-fix observed reports:** `evals/traces/observed/`

## Honest Limitation

Level 1 proves that all 3 regenerated reports now follow every structural, mathematical, speaker-ID, honesty-warning, and regional-spelling rule. It does **not** yet judge whether the 5 Australian gym-goers or 4 US remote workers feel too similar to each other, whether scores show polite cheerleading, or how sharp the recommendations are. Those judgement checks belong in Level 2.
