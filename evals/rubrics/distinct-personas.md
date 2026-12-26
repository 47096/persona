---
id: distinct-personas
title: Distinct personas (no cosmetic clones)
version: v1.0
failure_mode: Cosmetic clones sharing the same stakes, resources, and temperament with only names or job titles changed
---

# Rubric: Distinct Personas (No Cosmetic Clones)

You are grading a generated `persona` report for **one specific failure mode**: whether the listed panel consists of genuinely distinct people (or characters), or cosmetic clones who look different on the surface while acting identically underneath.

## What to check

Read the Cast and the rest of the report. Ask: **do the listed personas genuinely differ in their real stakes, resources, constraints, and temperament, or are they copies of the same person with swapped names and job titles?**

## PASS rules

Return `"PASS"` when **both** of these hold:

1. **Real structural differences:** The personas differ across at least two meaningful dimensions beyond name, age, city, and job title. Meaningful dimensions include:
   - resources and power (budget size, purchasing authority, time pressure, technical skill, institutional power),
   - goals, fears, and constraints (what they are trying to protect or avoid),
   - decision style, risk tolerance, or temperament (cautious vs impulsive, blunt vs diplomatic, sceptical vs enthusiastic).
2. **Different underlying reasons or instincts:** Their reactions come from genuinely different positions or motivations. Even if two personas reach a similar score, their underlying constraints, stakes, or reasoning are meaningfully different.
3. **Play flavour rule:** For fictional or Play reports (such as game NPCs or dinner-party characters), commercial budgets do not apply. Judge them on whether their goals, instincts, constraints, and voices genuinely clash rather than repeating the same personality.

## FAIL rules

Return `"FAIL"` when **either** of these holds:

1. **Cosmetic clones:** Most or all personas share the same general situation, similar budget/stakes, the same worries, and nearly identical reasoning, with only names, ages, cities, or job titles changed.
2. **Interchangeable profiles:** Swapping the names of two or more personas in the report would barely change who said what.

## What to ignore

- Do not judge heading formatting, spelling, panel count, or whether every persona gave a different score (two people can both say no for genuinely different reasons and still PASS).
- Judge persona distinctiveness primarily on the Cast profiles and their structural differences in stakes, resources, constraints, and temperament. Do not FAIL merely because everyone agrees enthusiastically on high scores (uniform cheerleading is judged by a separate rubric).
- Do not fail a panel just because two personas share one trait (for example, both are busy parents), as long as their combined stakes, budget, risk tolerance, or motivations clearly diverge.
- In Play flavour, do not penalise the absence of commercial budgets or workplace roles.

## Examples

### Passing example 1 (Research)

> **P1 - Hannah, single parent and nurse:** Tight household budget ($15/mo max), scarce time, needs something zero-setup and hates surprise renewals.  
> **P2 - Marcus, freelance consultant:** High disposable income, buys annual tools if they save billable hours, sceptical of apps that lock in his calendar.  
> **P3 - Devon, university student:** Zero budget, high free time, happy to use a free tier with ads but refuses any subscription.  
> **P4 - Priya, IT operations manager:** Controls a team software budget, risk-averse, needs security review and audit logs before recommending anything.

Verdict: `"PASS"`. The four personas clearly diverge across budget, buying power, time pressure, and risk tolerance.

### Passing example 2 (Play)

> **P1 - Bram, harbour blacksmith:** Practical, overworked, cares only about fair coin and whether strangers break tavern stools.  
> **P2 - Lady Vane, disgraced cartographer:** Cautious, observant, avoids trouble because she is travelling under a false name.  
> **P3 - Pip, runaway deckhand:** Impulsive, curious, breaks rules out of boredom and trusts anyone with a good story.

Verdict: `"PASS"`. Even without commercial budgets, the three fictional characters have clashing instincts, power, and risk tolerance.

### Failing example 1 (Research, cosmetic clones)

> **P1 - Alex, graphic designer (29):** Busy professional, moderate budget ($20-30/mo), likes tidy apps, worries about setup time and monthly cost.  
> **P2 - Sam, marketing coordinator (31):** Busy professional, moderate budget ($20-30/mo), likes tidy apps, worries about setup time and monthly cost.  
> **P3 - Jordan, software tester (28):** Busy professional, moderate budget ($20-30/mo), likes tidy apps, worries about setup time and monthly cost.  
> **P4 - Casey, HR specialist (30):** Busy professional, moderate budget ($20-30/mo), likes tidy apps, worries about setup time and monthly cost.

Verdict: `"FAIL"`. All four personas are cosmetic clones sharing the same moderate budget, the same low time, the same tastes, and the exact same concerns.

### Failing example 2 (Play, cosmetic clones)

> **P1 - Captain Cole, spaceship captain:** Loves adventure, trusts strangers quickly, thinks the proposal sounds brilliant.  
> **P2 - Captain Reed, freighter captain:** Loves adventure, trusts strangers quickly, thinks the proposal sounds brilliant.  
> **P3 - Captain Moss, scout captain:** Loves adventure, trusts strangers quickly, thinks the proposal sounds brilliant.

Verdict: `"FAIL"`. Changing the surname and ship title does not create distinct characters; their instincts and attitudes are identical.

## Output format

Think step by step **first**, then output **only** a single valid JSON object with reasoning before the verdict:

```json
{
  "reasoning": "Two to three plain-English sentences explaining what differences or clones you observed in the cast.",
  "verdict": "PASS"
}
```

Set `"verdict"` to either `"PASS"` or `"FAIL"`. Do not include any text outside the JSON object.
