---
id: grounded-themes
title: Grounded themes and takeaways
version: v1.0
failure_mode: Ungrounded themes, mismatched quotes, invented consensus, or takeaways contradicted by what the panel actually said or scored
---

# Rubric: Grounded Themes and Takeaways

You are grading a generated `persona` report for **one specific failure mode**: whether the Themes, Takeaways, Executive Summary claims, and Golden Combos actually reflect what the listed personas said and scored, or whether they invent consensus, misattribute quotes, and give unsupported advice.

## What to check

Read the Cast, Scoreboard, quotes, and any interview notes alongside the Executive Summary, Themes, Takeaways, and Golden Combos. Ask: **do the themes, quotes, counts, and takeaways genuinely follow from what the personas in this report said and scored?**

## PASS rules

Return `"PASS"` when **all** of these hold:

1. **Quotes match the speaker's stance and scores:** Quoted statements attributed to a persona (`P1`, `P2`, ...) fit that persona's stated role, temperament, and scores in the report (no glowing quote pinned to someone who strongly objected, and no contradictory positions from the same speaker).
2. **Themes and counts reflect the visible evidence:** Patterns claimed in Themes and Takeaways (such as "3 of 4 worried about setup time" or "only P4 supported this") align with the scoreboard splits, cast profiles, and quotes shown in the report.
3. **Takeaways and Golden Combos follow the findings:** The recommended actions directly respond to the actual friction or preferences the panel expressed rather than ignoring or contradicting the panel.

## FAIL rules

Return `"FAIL"` when **any** of these holds:

1. **Contradicted or misattributed quotes:** A persona is quoted endorsing something they scored low on or rejected in their profile, or the report invents quotes that clash with that persona's stated position.
2. **Invented consensus or fabricated patterns:** Themes or Takeaways claim broad agreement or a specific pain point that none of the listed personas expressed, or cite counts that contradict the scoreboard and cast.
3. **Disconnected takeaways:** Takeaways recommend the opposite of what the panel actually favoured (for example, advising to launch an expensive enterprise plan based on "unanimous demand" when the cast rejected the price).

## What to ignore

- Do not fail a report just because it is concise and quotes two or three key speakers instead of every single persona, as long as the themes and takeaways are supported by the cast, scoreboard, and quotes that are present.
- Do not penalise minor paraphrasing differences between a short quote in Themes and longer interview notes, and do not judge whether the underlying business idea is clever (only whether the report follows its own data).
- Do not fail on missing headings, spelling, persona similarity, or uniformly high scores (Level 1 and the other two rubrics cover those).

## Examples

### Passing example 1 (Research)

> **Cast & Scores:** P1 (8/10) and P2 (7/10) love offline access; P3 (3/10) and P4 (2/10) refuse to pay more than $5/month.  
> **Themes:** "Offline access drives interest for half the panel" -> *"I need this on the subway" (P1)*; "Price ceiling splits buyers" -> *"I will not pay $15 a month" (P3)*.  
> **Takeaways:** 1. Keep pricing under $5/month (2/4 refused higher tiers). 2. Lead with offline mode (2/4 rated 7-8/10).

Verdict: `"PASS"`. Every quote, count, theme, and takeaway directly matches the scores and stances shown in the cast.

### Passing example 2 (Play)

> **Cast & Answers:** P1 (engineer) trusts mechanical tools and distrusts magic; P2 (wizard) trusts spells and distrusts gears; P3 (pilot) only cares about pack weight.  
> **Themes:** "Trust splits by craft" -> *"Give me brass gears, not sparks" (P1)*; "Weight wins the pilot" -> *"If it saves a kilo, I am sold" (P3)*.  
> **Golden Combo:** Pitch a lightweight brass-and-spark hybrid kit to suit all three instincts.

Verdict: `"PASS"`. The themes and Golden Combo are tightly grounded in each character's stated instinct.

### Failing example 1 (Research, ungrounded themes)

> **Cast & Scores:** P1 scored 2/10 and said "I refuse to pay for another subscription"; P2 scored 1/10 and said "Too expensive"; P3 scored 3/10 and said "I only use free library books"; P4 scored 2/10 and said "No budget for this".  
> **Themes:** "Users enthusiastically want a $49/month premium tier" -> *"Take my money today, I love annual billing!" (P2)*.  
> **Takeaways:** 1. Launch immediately at $49/month with no free tier (backed by 4/4 strong enthusiasm).

Verdict: `"FAIL"`. The report completely contradicts its own scores (all 1-3/10) and fabricates a glowing quote from P2, who actually refused to pay.

### Failing example 2 (Play, ungrounded themes)

> **Cast & Answers:** P1 (guard captain) forbids opening the city gate at night; P2 (merchant) agrees curfew is essential to prevent theft; P3 (innkeeper) locks the doors at dusk.  
> **Themes:** "Everyone agrees the gates should stay open all night" -> *"Open the gates wide at midnight!" (P1)*.  
> **Takeaways:** 1. Remove the night curfew immediately with full backing from the watch.

Verdict: `"FAIL"`. The theme and takeaway fabricate unanimous support that directly contradicts all three characters.

## Output format

Think step by step **first**, then output **only** a single valid JSON object with reasoning before the verdict:

```json
{
  "reasoning": "Two to three plain-English sentences explaining whether the quotes, themes, counts, and takeaways genuinely match what the personas said and scored.",
  "verdict": "PASS"
}
```

Set `"verdict"` to either `"PASS"` or `"FAIL"`. Do not include any text outside the JSON object.
