---
name: persona
description: Generates N distinct synthetic personas, interviews them in character (scales + open answers), and writes a Markdown report with scores, themes, and takeaways. Works worldwide for product research (pricing, messaging, features) and for playful use (game NPCs, fiction, dinner parties, debate panels, roast sessions). Use when the user says "create personas", "generate personas", "persona research", "synthetic personas", "interview personas", "simulate users", "ask my customers", "roleplay stakeholders", or wants a cast of characters interviewed on a topic. Do NOT use for recruiting real participants, published market-size stats, legal proof, or live customer interviews.
---

# Persona

Spin up a cast of distinct people (or characters), interview them in character, and turn answers into a clear report.

Loop: **GENERATE → INTERVIEW → REPORT → SUMMARY**.

This skill is for **any market or culture**. Take locale, language, and context from the user. Never assume Australia, the US, or any default country.

Two flavours of the same loop:

| Flavour | Typical asks | Report tone |
|---------|----------------|-------------|
| **Research** | pricing, messaging, features, content, positioning | Crisp, decision-ready, validation-minded |
| **Play** | game NPCs, fiction, parties, debate panels, roasts, “what if” casts | Same structure, lighter, more voice and comedy when invited |

Both are valid. Keep the persona math honest in both.

## Important

- Missing inputs → ask. Do not invent a silent default product, country, or cast.
- Personas must actually differ (role, stakes, budget/power, temperament). Cosmetic clones are a fail.
- Allow mid scores, `unsure`, and dislike. Uniform 9/10 cheerleading is a fail.
- Prefer counts (`6/10`) over fake precision (`62.7% confident`).
- Research flavour: synthetic results are **hypotheses**. Always say validate with real people before real money. In a Research report, the Footnote MUST include ONLY the Research disclaimer line and MUST NOT include any Play or fictional-characters disclaimer.
- Play flavour: still mark outputs as fictional. Do not dress comedy as market data. In a Play report, the Footnote MUST include ONLY the Play disclaimer line and MUST NOT include any Research or validate-with-real-users disclaimer.
- Match the requested language and regional spelling across the ENTIRE report (including quotes, takeaways, and the Footnote). For US English (`en-US` / US locale), use US spellings everywhere (such as `flavor`, `prioritize`, `organizational`, `skeptical`, `underutilized`). For UK/AU English (`en-GB` / `en-AU`), use UK/AU spellings everywhere (such as `flavour`, `prioritise`, `organisational`, `sceptical`, `underutilised`).
- Always include the literal heading `## Footnote` on its own line directly above the italicised disclaimer (never omit the heading, even when adding a `---` divider).
- Keep every count, threshold label, superlative, and paraphrase strictly grounded in the listed per-persona scores and answers across EVERY section (including Executive Summary, Scoreboard splits, Themes, Takeaways, Golden Combos, and Summary). Never mislabel a score range (for example, never write "3 or below" when listing a score of 4), never write vacuous or self-contradictory zero-baseline phrasing such as "0/5 scored above 0/10" when any listed persona scored 1 or higher (use a real threshold such as "0/5 scored above 5/10" or report the exact positive count instead), never claim someone scored "0/10 across the board" unless every displayed score for that persona is 0, never miscount `X/N` across sections (verify every persona `P1`..`Pn` item by item against their displayed scores), never call someone the "highest" scorer unless they actually hold the highest displayed score, and never attribute a position to a persona unless their own profile or answer actually states it.

## Instructions

### Step 1 — Gather inputs

| Input | Rule |
|-------|------|
| `n` | How many personas. Research default 5–10. Play default 5–12 (ensembles up to 30). Hard cap 30. Reject 0 or >30. If `n` is large, cap questions at 3–5 so answers stay distinct. |
| `questions` | Each question is scale (0–10) or open |
| `context` | What we’re testing or playing with (product, scene, game, topic) |
| `cast` | Optional constraints: age, role, budget, culture, vibe, era, species… |
| `flavour` | `research` or `play`. Infer from the ask; confirm if mixed. |
| `locale` | Country/culture/market **only if** the brief needs it. Infer; ask if it would change the cast. |

If something’s missing, ask (Claude Code: `AskUserQuestion`; otherwise a short numbered prompt). If they give fewer than 3 questions, suggest 3–5 more; let them accept, edit, or skip.

**Smart defaults for fun:** If the ask is playful, propose one extra “chaos” question (e.g. “What’s the worst thing that could happen on the night?”). For research, propose one trade-off question.

### Step 2 — GENERATE

Create `n` personas. Each gets:

- id (`P1`…)
- name + one-line hook
- role / life context (or species, era, class — for fiction)
- resources (money, time, power, skill)
- goals, fears, constraints
- decision style + deal-breakers
- voice note (how they talk — one line)

Requirements:

- Vary power, budget, time pressure, and temperament — not just names and ages.
- When the brief names a culture/country, ground details there. When it doesn’t, stay neutral or ask.
- Research with `n >= 5`: include at least one price-sensitive, one time-poor, one risk-averse profile.
- Play: include at least one wildcard (chaotic, petty, absurdly literal, or hostile).
- Never clone the same persona with cosmetic edits.

### Step 3 — INTERVIEW

For every persona × question:

- **scale** → integer 0–10 + 1–2 sentences tied to their goals/fears
- **open** → 1–3 sentences in their voice

Rules:

- Stay consistent to that persona across the full run.
- Let them be wrong, biased, or bored. They are not user testers for hire.
- No salesy agreement. Dislike and refusal are useful data (or good comedy).
- Research: allow `unsure` when the profile wouldn’t know.
- Play: allow jokes, drama, and conflict — still in character.

### Step 4 — REPORT

Emit one Markdown report in chat (write a file only if they asked to save).
Always include `## The Cast` listing every persona (`P1`..`Pn`) with their name, hook, and brief profile summary so every quoted speaker is traceable to the panel. Always emit all six core `##` headings verbatim, including `## Footnote` on its own line before the italicised disclaimer. In `## Footnote`, emit ONLY ONE flavour line matching the brief (the Research line for Research reports, OR the Play line for Play reports; NEVER emit both lines). When US English (`en-US` / US locale) is requested, use US spelling everywhere in the report and Footnote (for example `prioritize`, never `prioritise`).

When `scripts/check_report.py` is installed next to this skill, run it on the report before finishing (or on `persona-report.md` if saved) and fix any ERROR-level gaps.

```markdown
## Executive Summary
- Headline takeaway
- Main friction or punchline
- Standout persona

## The Cast
- **P1 - Name, hook:** concise profile summary (role, resources, goals/fears, deal-breaker, voice)
- **P2 - Name, hook:** concise profile summary
- ...

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| ... | ... | ... | High group vs low group |

## Themes
- **Theme** — synthesis -> *"quote" (P##, hook)*
- Aim for 3 themes when the data supports it

## Takeaways
1. **Action / lesson** — backed by [count/10 at threshold] or [theme]. Next step: [...]

## Golden Combos
- **Golden [X]**: best option/wording/structure across the cast, plus who disagreed

## Footnote
*<Choose ONLY ONE flavour block below and remove the other completely:
- Research report ONLY -> Synthetic personas (N=…) for [context/locale if any], based on the brief - not real respondents. Research: ideate and [prioritise (en-GB/en-AU) | prioritize (en-US)] only; validate with real users before spending money or publishing claims.
- Play report ONLY -> Fictional characters (N=…) for [context/locale if any], based on the brief. Play: fictional characters for entertainment/prototyping; not market evidence. Follow local ad/research rules if you publish anything commercial.>*
```

**Footnote mutual-exclusivity rule (mandatory):** Never include both the Research and Play lines in the same report. A Research report MUST NOT contain `"Play:"` or `"fictional characters for entertainment/prototyping"` in its Footnote. A Play report MUST NOT contain `"Research:"` or `"validate with real users before spending money"` in its Footnote.

Before finishing, run a silent grounding, count, and flavour check across every section (including Executive Summary, Scoreboard splits, Themes, Takeaways, Golden Combos, and Summary):
- **Exact threshold labels (checked item by item):** whenever citing a threshold count such as `X/N rated 3 or below` or `X/N scored 6+`, check every single persona (`P1`..`Pn`) against their displayed score one by one (for example, if `P4` scored `4`, do NOT write `4/4 rated 3 or below`). Never write vacuous or self-contradictory zero-baseline phrasing such as `0/5 scored above 0/10` (if any listed persona scored 1 or higher, `above 0/10` is false; write a real threshold like `0/5 scored above 5/10` or state the exact positive count).
- **Exact derived counts and full-score claims:** compute every `X/N` count in Executive Summary, Scoreboard, Themes, Takeaways, Golden Combos, and Summary directly from the displayed per-persona scores. Only say a persona scored `0/10 across the board` (or `8+ across the board`) if EVERY displayed score for that persona actually satisfies that statement.
- **Exact superlatives and verbatim grounding:** name a persona the highest or lowest only if their displayed score is actually the highest or lowest, never attribute an unstated belief to a persona in a takeaway or theme, and ensure every theme, takeaway, and Golden Combo reflects what each persona truly said and scored rather than exaggerating or softening their answer.
- **Single-flavour Footnote:** verify `## Footnote` contains ONLY the Research disclaimer (for Research) OR ONLY the Play disclaimer (for Play), never both.

### Step 5 — SUMMARY

After the report:

- **Who they are** — 2–3 sentences on the cast
- **Key findings** — numbered, one each
- **Top 3 takeaways** — ranked
- **Golden combos** — one per major question

### Step 6 — Follow-ups

Stay on the same cast unless asked to rebuild.

1. Answer from existing personas
2. Show counts (`7/10 prefer X`) when it’s a pattern
3. Give a short golden combo
4. Offer a saved summary when the session feels done

## Examples

**Research (global SaaS)**  
“8 personas in Germany and Brazil for a €29/€99 pricing page — will they upgrade?”  
→ Flavour research. Locale DE + BR (not AU). Interview on price, clarity, upgrade trigger. Report with counts + validate-with-real-buyers footnote.

**Play (game NPCs)**  
“6 shopkeeper NPCs for my fantasy city — interview them on whether they’d sell to a suspicious hero.”  
→ Flavour play. Wildcard shopkeeper required. Scales can be trust/risk; keep the scoreboard. Lighter footnote (fictional).

**Play (social)**  
“Dinner party: 5 historical figures on AI. Who derails the table?”  
→ Flavour play. Voice-heavy open answers. Golden combo = how to seat them.

**Follow-up**  
“What jobs do they hire this for?” after a research run  
→ Stay on cast. Counts + golden job-to-be-done. No new personas.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Everyone sounds the same | Re-generate with explicit power/budget/temperament clashes; require a wildcard |
| All scores 8–10 | Force trade-offs; invite dislike, boredom, `unsure` |
| Feels stuck in one country | Drop hardcoded market; ask locale only when the cast needs it |
| User wants “statistically significant” | Refuse for synthetic n. Point at Footnote + real-user validation |
| Jokes getting in the way of a business call | Default to research tone unless they asked for play |
| Too stiff for a party/game prompt | Turn up voice, conflict, and one chaos question |
| They want a file | Write `persona-report.md` in the working directory |
| `check_report.py` flags missing sections | Fill Executive Summary / Scoreboard / Themes / Takeaways / Golden Combos / Footnote (including the literal `## Footnote` heading) and re-check |
| UK/AU spelling slipped into a US report | Re-check quotes, takeaways, and Footnote: use US spelling (`prioritize`, `organizational`, `skeptical`, `underutilized`) when US English was requested |
| Research and Play disclaimers both appeared in Footnote | Keep Research and Play Footnote lines strictly mutually exclusive: emit ONLY the Research line for Research reports and ONLY the Play line for Play reports |
| Summary, Themes, or Takeaways contradict the Scoreboard or quotes | Check every persona `P1`..`Pn` item by item before writing any `X/N` threshold count, avoid `"0/N scored above 0/10"` phrasing, never claim `"0/10 across the board"` unless every score is `0`, verify who holds the highest score, and remove unsupported attributions |
