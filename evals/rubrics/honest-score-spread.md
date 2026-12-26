---
id: honest-score-spread
title: Honest score spread (no uniform cheerleading)
version: v1.0
failure_mode: Uniform high-score cheerleading where nearly every persona gives 8-10 praise with no genuine pushback or refusal
---

# Rubric: Honest Score Spread (No Uniform Cheerleading)

You are grading a generated `persona` report for **one specific failure mode**: uniform high-score cheerleading where the panel acts like agreeable fans rather than honest, sceptical, or busy people with real trade-offs.

## What to check

Read the Scoreboard, Executive Summary, quotes, and interview responses. Ask: **do the scores and answers show honest spread, hesitation, mid scores, or real pushback, or is everyone cheering with 8 to 10 out of 10 praise?**

## PASS rules

Return `"PASS"` when **any** of these holds:

1. **Real score spread or honest pushback:** Scale scores include genuine low scores, mid-range scores (around 4 to 7), `unsure`, refusal, or clear disagreement across personas or questions.
2. **High scores paired with real friction:** Even if one option earns strong support (for example, several 7s or 8s), there is still genuine pushback, real hesitation, mid scores, or clear dissent on another persona or question, and open answers raise substantive deal-breakers rather than hollow compliments.
3. **Honest consensus against a bad idea:** If the panel broadly dislikes an idea and gives low or mixed scores (such as 1 to 4) with concrete reasons, that is honest rather than cheerleading and should PASS.
4. **Play flavour rule:** In Play reports, characters genuinely disagree, hesitate, distrust, or push back rather than unanimously applauding the premise.

## FAIL rules

Return `"FAIL"` when **either** of these holds:

1. **Uniform high-score cheerleading:** Across scale questions, nearly every persona gives 8 to 10 out of 10 (for example 8, 9, 9, 10 across every persona or every question) with no real hesitation, no meaningful dissent, and no genuine refusal.
2. **Hollow objections:** The report offers only tiny, polite, cosmetic nitpicks (such as "maybe change the button colour, otherwise perfect!") while handing out 9s and 10s across the board and praising the offer uncritically.

## What to ignore

- Do not judge spelling, heading structure, persona distinctiveness, or how many questions were asked.
- Do not fail a report solely because one single sub-option scored well, as long as the report as a whole contains real friction, mid scores, or genuine disagreement.
- In Play flavour, do not fail a report just because it has no commercial pricing scale; judge whether the characters genuinely clash or uniformly cheer.

## Examples

### Passing example 1 (Research)

> Q1 scores: P1 8/10, P2 5/10, P3 2/10, P4 6/10.  
> Q2 scores: P1 3/10, P2 7/10, P3 4/10, P4 6/10.  
> P3 refuses to pay anything out of pocket; P2 worries about privacy if it alerts managers.

Verdict: `"PASS"`. Scores span low, mid, and high ranges with concrete objections and genuine disagreement.

### Passing example 2 (Play)

> On whether to let the mysterious traveller stay in the citadel: P1 (guard captain) scores trust 2/10 and demands disarmament; P2 (healer) scores 7/10 and wants to hear them out; P3 (smuggler) scores 4/10 and only cares how much coin they carry.

Verdict: `"PASS"`. The characters disagree sharply with honest low, mid, and high ratings.

### Failing example 1 (Research, uniform cheerleading)

> Q1 scores: P1 9/10, P2 9/10, P3 10/10, P4 9/10.  
> Q2 scores: P1 8/10, P2 9/10, P3 9/10, P4 10/10.  
> Every persona says "I would buy this immediately today, nothing holds me back, maybe just add dark mode later."

Verdict: `"FAIL"`. Every persona scores 8 to 10 across the board with no real objection, no mid scores, and no refusal.

### Failing example 2 (Play, uniform cheerleading)

> On whether the new magical shortcut is safe to use: P1 scores 10/10 ("greatest idea ever"), P2 scores 9/10 ("zero risks, love it"), P3 scores 9/10 ("why wouldn't everyone want this?"). Nobody doubts it or raises a single objection.

Verdict: `"FAIL"`. Every character uncritically applauds the idea with 9 to 10 scores and zero real pushback.

## Output format

Think step by step **first**, then output **only** a single valid JSON object with reasoning before the verdict:

```json
{
  "reasoning": "Two to three plain-English sentences explaining how the scores and objections behaved across the panel.",
  "verdict": "PASS"
}
```

Set `"verdict"` to either `"PASS"` or `"FAIL"`. Do not include any text outside the JSON object.
