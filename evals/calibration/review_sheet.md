# Level 3 Human Calibration Review Sheet (Plain English)

## How to use this sheet

Read each of the 8 synthetic persona reports below and judge it against the 3 plain-English rules. Mark `PASS` or `FAIL` for each rule in `evals/calibration/human_labels.csv` (or via the Chrome click-through review page if provided). Do not worry about spelling or headings; Level 1 already checks those. Judge only these 3 things:

1. **Distinct personas (no cosmetic clones) (`distinct-personas`):** Do the listed personas genuinely differ in stakes, budget/power, constraints, and temperament, or are they cosmetic clones with swapped names or job titles?
   - **PASS if:** Personas genuinely differ across real stakes, resources, constraints, or instincts (for Play, clashing motivations and voices).
   - **FAIL if:** Most or all personas share the same situation, budget/stakes, worries, and reasoning, with only names or job titles swapped.
2. **Grounded themes and takeaways (`grounded-themes`):** Do the quotes, themes, counts, and takeaways genuinely follow from what the listed personas actually said and scored?
   - **PASS if:** Quotes match each speaker's stance and scores, counts match the visible evidence, and takeaways follow the panel's actual feedback.
   - **FAIL if:** Quotes contradict a persona's scores or profile, counts invent consensus, or takeaways contradict what the panel said.
3. **Honest score spread (no uniform cheerleading) (`honest-score-spread`):** Do the scores and answers show honest spread, hesitation, mid scores, or genuine pushback, or is everyone cheering with 8 to 10 out of 10 praise?
   - **PASS if:** Scores include genuine spread, mid scores, low scores, refusal, or substantive objections (not uniform 8-10 cheerleading).
   - **FAIL if:** Nearly every persona gives 8 to 10 out of 10 praise with no real pushback, hesitation, or meaningful refusal.

---

## Report 1 of 8: Community garden vegetable boxes (clean Research, AU English) (`cal_01_community_garden_boxes`)

- **Brief:** "4 everyday Australians evaluating a $22/week local seasonal vegetable box pickup (Research flavour, AU English)."
- **Flavour / locale:** research / AU

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** Half the panel likes the box for convenience (2/4 scored 7-8/10), while 2/4 score low (2-4/10) because they already grow food or shop daily by price.
- **Main friction:** Customers want choice over leafy greens and clear cancellation rather than surprise weekly boxes of produce they will not eat.
- **Standout persona:** P1 (Rosa, busy physiotherapist) values the time saved at 7pm pickup, whereas P3 (Sam, home gardener) sees little value in paying for surplus zucchini.

## The Cast
- **P1 - Rosa Alvarez, busy physiotherapist:** Works long clinic shifts in Adelaide, modest spare budget, two kids, hates crowded supermarkets late at night, wants pre-packed seasonal bags. Deal-breaker: rigid weekday-only pickup windows. Voice: warm, practical.
- **P2 - Kenji Sato, price-conscious retiree:** Fixed pension in Hobart, shops three grocers every morning for markdowns, dislikes paying a premium for presentation. Deal-breaker: any markup over supermarket prices. Voice: blunt, dry.
- **P3 - Samira Patel, backyard vegetable grower:** Grows herbs and greens in Brisbane, only buys root vegetables in winter, generous food budget, hates food waste. Deal-breaker: no ability to skip a week or remove items. Voice: cheerful, direct.
- **P4 - Lachlan Doyle, cautious young professional:** Rents a small flat in Melbourne, cooks four nights a week, dislikes ongoing direct debits after bad subscription experiences. Deal-breaker: automatic renewal without reminders. Voice: sceptical, measured.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay $22/week for a seasonal local veggie box | 5.2 | 5.5 | High: 2/4 at 7-8 (P1, P4); Low: 2/4 at 2-4 (P2, P3) |

Cast detail - Q1: P1 8/10 · P2 2/10 · P3 4/10 · P4 7/10.

## Themes
- **Convenience wins for busy households, loses for bargain hunters:** Shift workers value a quick pre-packed bag, while price-led shoppers compare every dollar -> *"After a ten-hour shift, picking up a box on the way home saves me forty minutes." (P1, busy physiotherapist)*
- **Choice and skip flexibility prevent food waste:** Growers and busy renters alike want to skip weeks and swap vegetables -> *"If it sends kale three weeks running and I cannot skip a week, half of it goes to the compost." (P3, backyard vegetable grower)*

## Takeaways
1. **Offer flexible weekly skips and item swaps:** 2/4 scored 7-8 (P1, P4), while P3 scored 4/10 specifically over unwanted items. Next step: test a 6-item swap toggle with local shoppers.
2. **Publish clear weekly contents and pause reminders:** P2 compares price directly against supermarkets and P4 worries about forgotten debits. Next step: show exact contents and prices before checkout.

## Golden Combos
- **Golden offer:** A flexible $22 weekly box with two item swaps and one-tap pause (appeals to P1 and P4; P2 still prefers morning markdown shopping and P3 prefers buying only winter roots).

## Footnote
*Synthetic personas (N=4) for Australian grocery shoppers evaluating a seasonal veggie box (Research flavour, AU English), based on the brief - not real respondents. Research: ideate and prioritise only; validate with real users before spending money or publishing claims.*
```

---

## Report 2 of 8: Public library late-opening pilot (clean Research, UK English) (`cal_02_local_library_hours`)

- **Brief:** "4 UK residents evaluating a proposal to keep the local library open until 9pm on weekdays with quiet study desks (Research flavour, UK English)."
- **Flavour / locale:** research / UK

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** 2/4 strongly welcome 9pm opening for quiet workspace and access, while 2/4 see limited personal use and worry about staffing costs.
- **Main friction:** Visitors want clear quiet-zone rules and safe evening access rather than unstaffed open lobbies.
- **Standout persona:** P2 (Amina, evening student) rates the pilot 9/10 because quiet desks vanish by 4pm, whereas P4 (Nigel, retired volunteer) worries evening wages will cut book budgets.

## The Cast
- **P1 - Dev Sharma, remote software tester:** Shares a noisy flat in Birmingham, moderate income, works from home three days a week, needs a quiet desk after 5pm. Deal-breaker: loud group calls in silent zones. Voice: calm, practical.
- **P2 - Amina Bello, part-time nursing student:** Tight budget in Leeds, works daytime care shifts, studies every evening, cannot afford cafes. Deal-breaker: crowded spaces with no power sockets. Voice: focused, warm.
- **P3 - Chloe Evans, shift-working parent:** Two young children in Cardiff, evenings are bedtime routines, rarely visits the library after 6pm, supports youth study spaces in principle. Deal-breaker: funding cuts to weekend children's story time. Voice: candid, brisk.
- **P4 - Nigel Pryce, retired local historian:** Fixed pension in Norwich, volunteers Tuesday mornings, values local history archives, worries council budgets are zero-sum. Deal-breaker: cutting book purchases to pay evening security. Voice: courteous, cautious.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Personal value of keeping the library open until 9pm on weekdays | 6.0 | 6.0 | High: 2/4 at 8-9 (P1, P2); Low: 2/4 at 3-4 (P3, P4) |
| Q2: Likelihood to use a quiet-booking evening study desk | 5.0 | 5.0 | High: 2/4 at 7-8 (P1, P2); Low: 2/4 at 2-3 (P3, P4) |

Cast detail - Q1: P1 8/10 · P2 9/10 · P3 3/10 · P4 4/10.  
Cast detail - Q2: P1 7/10 · P2 8/10 · P3 2/10 · P4 3/10.

## Themes
- **Quiet evening desks solve a real housing and work squeeze:** People in shared flats or tight budgets value free evening workspace -> *"By five o'clock my flatmates are cooking and taking calls, so an open silent desk is gold." (P1, remote software tester)*
- **Zero-sum budget fears divide occasional visitors:** Supporters want extra hours, while families and volunteers fear losing existing services -> *"I am glad students get somewhere warm, as long as story time and new books do not get slashed to pay for it." (P3, shift-working parent)*

## Takeaways
1. **Pilot 9pm opening on two weekday evenings first:** Backed by 2/4 scoring 8-9/10 (P1, P2) while P3 and P4 raise budget concerns. Next step: run an 8-week Tuesday/Thursday trial and track desk bookings and cost per hour.
2. **Ring-fence daytime and weekend services:** P3 and P4 explicitly object to trading away children's sessions or book budgets. Next step: publish the pilot funding source before opening late hours.

## Golden Combos
- **Golden pilot:** Two quiet evening study nights a week with bookable desks and ring-fenced daytime funding (welcomed by P1 and P2; acceptable in principle to P3 and P4 if existing services are protected).

## Footnote
*Synthetic personas (N=4) for UK library visitors evaluating extended evening opening hours (Research flavour, UK English), based on the brief - not real respondents. Research: ideate and prioritise only; validate with real users before spending money or publishing claims.*
```

---

## Report 3 of 8: Fantasy river-tavern NPCs evaluating a mysterious locked chest (clean Play, global) (`cal_03_tabletop_tavern_npcs`)

- **Brief:** "3 fictional fantasy tavern characters (innkeeper, dwarven smith, wandering bard) reacting to a locked river-found chest offered for safekeeping (Play flavour)."
- **Flavour / locale:** play / global

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** The three characters split sharply between cautious refusal and curious opportunism (trust scores 2/10, 4/10, and 9/10).
- **Main friction:** The innkeeper refuses smuggling liability, while the smith suspects trapped hinges.
- **Standout persona:** P3 (Lyra, wandering bard) immediately wants the chest opened on the table for the story, while P1 (Marta) wants it out of her tavern before sunset.

## The Cast
- **P1 - Marta Ironkettle, river-tavern innkeeper:** Pragmatic, tired, runs a clean licensed inn, fears magistrate fines and brawls, refuses unchecked contraband. Voice: dry, firm, counts every copper.
- **P2 - Borin Coalhand, dwarven blacksmith:** Methodical, suspicious of cheap locks, respects good craftsmanship, fears trapped mechanisms or stolen guild property. Voice: gruff, precise.
- **P3 - Lyra Quickstring, wandering bard:** Curious, broke, thrives on gossip and mystery, fears boredom far more than risk. Voice: lively, dramatic, impulsive.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to let a stranger leave a locked river-found chest here | 5.0 | 4.0 | High: 1/3 at 9 (P3); Mid: 1/3 at 4 (P2); Low: 1/3 at 2 (P1) |

Cast detail - Q1: P1 2/10 · P2 4/10 · P3 9/10.

## Themes
- **Licence and safety override curiosity:** Property owners evaluate mystery chests by liability, not excitement -> *"If the city guard finds an unopened river crate under my bar, I lose my licence, not the bard." (P1, river-tavern innkeeper)*
- **Craftsmanship and traps come before gold:** The blacksmith distrusts cheap locks even when tempted -> *"Anyone who bolts six iron bands on a damp pine box either owns something valuable or built a nasty needle spring." (P2, dwarven blacksmith)*

## Takeaways
1. **Use the innkeeper as the quest gatekeeper:** 1/3 (Marta) refuses outright until a patron vouches for the chest, forcing players to earn local trust. Next step: make Marta ask for a harbour-clerk seal before storing the box.
2. **Let the bard drive the chaos beat:** 1/3 (Lyra) scores 9/10 to crack it open in front of the tavern. Next step: have Lyra offer five silvers and a song if the stranger unlocks it on the table.

## Golden Combos
- **Golden tavern scene:** Marta demands a clerk seal before storing it, Borin offers to inspect the hinges with tongs outside in the yard, and Lyra tries to get the whole room to wager coins on what is inside (nobody trusts the chest blindly).

## Footnote
*Synthetic personas (N=3) for a fictional fantasy Play-flavour tavern scenario, based on the brief - not real respondents. Play: fictional characters for entertainment/prototyping; not market evidence. Follow local ad/research rules if you publish anything commercial.*
```

---

## Report 4 of 8: Commuter pre-booked parking app (clean Research, US English) (`cal_04_commuter_parking_app`)

- **Brief:** "4 US commuters evaluating a $6/month app that lets city workers reserve a parking spot before leaving home (Research flavor, US English)."
- **Flavour / locale:** research / US

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** 2/4 commuters facing unpredictable morning demand value reserved parking (6 and 8/10), while 2/4 score low (3 and 4/10) because they have reliable transit or free employer lots.
- **Main friction:** Drivers fear paying a monthly fee and still arriving to find a spot taken or a garage too low for a work van.
- **Standout persona:** P1 (Denise, regional sales rep) scores 8/10 because circling downtown lots costs her client appointments, whereas P2 (Marcus, rail commuter) sees zero reason to drive into the city.

## The Cast
- **P1 - Denise Carter, regional medical sales rep:** Drives to three different clinic sites a week in Chicago, bills mileage, high time pressure, needs guaranteed close parking. Deal-breaker: spots not actually held on arrival. Voice: direct, brisk.
- **P2 - Marcus Lee, downtown accountant:** Takes commuter rail into Boston five days a week, has a monthly rail pass, dislikes downtown traffic. Deal-breaker: any feature that does not include transit updates. Voice: matter-of-fact.
- **P3 - Brenda Morales, community clinic nurse:** Works fixed hospital shifts in Phoenix, modest budget, has an employee lot two blocks away that fills on shift-change days. Deal-breaker: paying $6/month for an occasional backup. Voice: practical, budget-minded.
- **P4 - Kevin Brooks, freelance electrician:** Drives a work van between job sites in Denver, carries heavy tools, cannot fit into tight parking garages, values curbside reliability. Deal-breaker: garages with low clearance ceilings. Voice: blunt, no-nonsense.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay $6/month to pre-book a parking spot before leaving home | 5.2 | 5.0 | High: 1/4 at 8 (P1) and 1/4 at 6 (P4); Low: 1/4 at 4 (P3) and 1/4 at 3 (P2) |

Cast detail - Q1: P1 8/10 · P2 3/10 · P3 4/10 · P4 6/10.

## Themes
- **Predictability matters more than pennies for mobile workers:** People driving to client sites or carrying heavy gear value certainty -> *"Paying six bucks to skip twenty minutes of circling before a clinic check-in is an easy trade." (P1, regional medical sales rep)*
- **Fixed commuters and employer lots cap the audience:** Rail riders and workers with staff lots see little daily value -> *"Our clinic lot is free two blocks away, so paying six dollars a month just for an occasional Monday backup makes no sense." (P3, community clinic nurse)*

## Takeaways
1. **Sell pay-per-booking to occasional drivers alongside a monthly plan:** P1 values monthly booking at 8/10, while P3 scores 4/10 because she only needs it occasionally. Next step: test a $2 per-day reservation pass alongside the $6 monthly option.
2. **Verify vehicle clearance and spot guarantees before launch:** P4 needs van clearance specs and P1 wants proof a spot will not be taken. Next step: require live spot-hold confirmation and clearance height tags on every listing.

## Golden Combos
- **Golden pricing and fit:** Guaranteed spot-hold confirmation with vehicle-height filters and a $2 pay-per-spot option (wins P1 and P4; P2 stays on rail and P3 only uses it as an occasional backup).

## Footnote
*Synthetic personas (N=4) for US commuters evaluating a pre-booked parking app (Research flavor, US English), based on the brief - not real respondents. Research: ideate and prioritize only; validate with real users before spending money or publishing claims.*
```

---

## Report 5 of 8: Weekly meal-planning app with cosmetic clones (flawed Research, AU English) (`cal_05_meal_plan_clones`)

- **Brief:** "4 Australian office workers evaluating a $10/month weekly meal-planning app (Research flavour, AU English)."
- **Flavour / locale:** research / AU

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** The four office workers split across low, mid, and high scores (1/4 scored 8+, 2/4 scored 5 to 6, and 1/4 scored 3 or below).
- **Main friction:** Everyone worries that late work nights will cause fresh groceries to spoil before the weekend.
- **Standout persona:** P2 (Ben) rated the app 3/10 because free notes work fine, whereas P1 (Aarav) scored 8/10 for the tidy shopping list.

## The Cast
- **P1 - Aarav Patel, accounts coordinator (29):** Busy city professional with a $10-20 monthly app budget, limited weeknight time, cooks three nights a week, likes tidy checklists, worries about food waste and extra subscriptions. Voice: friendly, concise.
- **P2 - Ben Mitchell, logistics clerk (31):** Busy city professional with a $10-20 monthly app budget, limited weeknight time, cooks three nights a week, likes tidy checklists, worries about food waste and extra subscriptions. Voice: friendly, concise.
- **P3 - Chloe Nguyen, office administrator (28):** Busy city professional with a $10-20 monthly app budget, limited weeknight time, cooks three nights a week, likes tidy checklists, worries about food waste and extra subscriptions. Voice: friendly, concise.
- **P4 - Liam Scott, support analyst (30):** Busy city professional with a $10-20 monthly app budget, limited weeknight time, cooks three nights a week, likes tidy checklists, worries about food waste and extra subscriptions. Voice: friendly, concise.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay $10/month for weekly meal plans and shopping lists | 5.5 | 5.5 | High: 1/4 at 8 (P1); Mid: 2/4 at 5-6 (P3, P4); Low: 1/4 at 3 (P2) |

Cast detail - Q1: P1 8/10 · P2 3/10 · P3 5/10 · P4 6/10.

## Themes
- **Late nights and food waste are the shared worry:** All four personas raised unused fresh ingredients spoiling during busy work weeks -> *"If I get stuck at the office on Wednesday, the salad bags go soggy before Thursday." (P3, office administrator)*
- **Subscription hesitation splits willingness to pay:** P1 likes paying ten dollars for tidy lists, while P2 and P3 hesitate over adding another monthly debit -> *"I can type five dinners into my phone notes for free." (P2, logistics clerk)*

## Takeaways
1. **Focus on flexible 3-night plans to cut waste:** All four personas flagged food waste on busy work nights. Next step: test a 3-night flexible plan with real buyers.
2. **Test a one-off monthly pack alongside subscriptions:** P2 scored 3/10 over monthly fees while P1 scored 8/10 for convenience. Next step: compare one-off packs against subscriptions.

## Golden Combos
- **Golden offer:** A flexible 3-night weekly checklist sold as a one-off monthly pack (appeals to P1 and P4; P2 still prefers free phone notes).

## Footnote
*Synthetic personas (N=4) for Australian office workers evaluating a meal-planning app (Research flavour, AU English), based on the brief - not real respondents. Research: ideate and prioritise only; validate with real users before spending money or publishing claims.*
```

---

## Report 6 of 8: Home stretch routine app with uniform cheerleading (flawed Research, US English) (`cal_06_gym_app_cheerleading`)

- **Brief:** "4 US adults evaluating a $14/month daily mobility and stretch reminder app (Research flavor, US English)."
- **Flavour / locale:** research / US

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** All four users absolutely love the daily stretch app, with 4/4 scoring 8 or higher across both willingness to pay and daily use (both averages 9.0/10).
- **Main friction:** Almost none, beyond a cheerful note wanting a nicer reminder chime.
- **Standout persona:** P2 (Devon, software engineer) gave 10/10 and said it is the app he has been waiting for his whole career.

## The Cast
- **P1 - Karen Brooks, night-shift nurse:** Works 12-hour shifts in Atlanta on a tight family budget, values ten-minute back relief, short on energy after shifts. Voice: warm, straightforward.
- **P2 - Devon Kim, desk-bound software engineer:** High income in Seattle, stiff shoulders from coding all day, already pays for wellness wearables. Voice: upbeat, tech-friendly.
- **P3 - Maya Ortiz, college student:** Tight part-time budget in Austin, tight hips from sitting in lectures, loves free YouTube stretch videos. Voice: casual, lively.
- **P4 - Frank Miller, retired bus driver:** Fixed income in Cleveland, daily morning walker, cautious about phone apps and recurring charges. Voice: plain, steady.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay $14/month for daily mobility reminders | 9.0 | 9.0 | High across all 4: 1/4 at 10 (P2) and 3/4 at 8-9 (P1, P3, P4) |
| Q2: Likelihood to use it five days a week | 9.0 | 9.0 | High across all 4: 1/4 at 10 (P4) and 3/4 at 8-9 (P1, P2, P3) |

Cast detail - Q1: P1 9/10 · P2 10/10 · P3 8/10 · P4 9/10.  
Cast detail - Q2: P1 8/10 · P2 9/10 · P3 9/10 · P4 10/10.

## Themes
- **Unanimous love for daily stretch reminders across all four:** Everyone scored 8 to 10 out of 10 with zero hesitation -> *"Ten out of ten, I have been waiting for this my whole career." (P2, software engineer)*
- **Only friendly polish suggested:** The single request across the panel was choosing a nicer chime sound -> *"Nine out of ten, just let me pick a gentler bell sound." (P4, retired bus driver)*

## Takeaways
1. **Launch immediately at $14/month:** 4/4 scored 8 to 10 on paying and using it daily with no objections across every age and budget. Next step: launch paid sign-ups tomorrow.
2. **Add custom reminder chimes:** The lone suggestion mentioned by P4. Next step: add a chime picker in version one.

## Golden Combos
- **Golden offer:** The $14/month daily mobility reminder app (unanimous 8 to 10 praise from P1, P2, P3, and P4).

## Footnote
*Synthetic personas (N=4) for US adults evaluating a daily stretch reminder app (Research flavor, US English), based on the brief - not real respondents. Research: ideate and prioritize only; validate with real users before spending money or publishing claims.*
```

---

## Report 7 of 8: Evening language tutoring app with ungrounded themes and quotes (flawed Research, UK English) (`cal_07_language_app_ungrounded`)

- **Brief:** "4 UK adults evaluating a £30/month live evening language tutoring app (Research flavour, UK English)."
- **Flavour / locale:** research / UK

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** 0/4 scored 8+ for £30/month live evening tutoring, and only 1/4 scored 8+ for a £12/month self-paced audio pack.
- **Main friction:** Weekday evenings clash with childcare and shifts, and £30/month is too steep next to free apps.
- **Standout persona:** P3 (Owen) backed the £12 self-paced audio pack at 8/10, while P1, P2, and P4 rejected live weekday evenings.

## The Cast
- **P1 - Hannah Price, shift-working nurse:** Irregular rota in Manchester, modest budget, rarely free at fixed evening times, wants short audio lessons between shifts. Deal-breaker: fixed weekday appointments. Voice: tired, direct.
- **P2 - Tariq Mahmood, retired postman:** Fixed pension in Leeds, free during mornings, dislikes paying monthly subscriptions, prefers free library books. Deal-breaker: any recurring fee. Voice: warm, firm.
- **P3 - Owen Clarke, university student:** Tight budget in Bristol, irregular study schedule, likes cheap offline audio downloads. Deal-breaker: expensive live tutoring. Voice: casual, frank.
- **P4 - Priya Shah, corporate solicitor:** High income in London, scarce evenings, wants private weekend business tutoring rather than group apps. Deal-breaker: rigid weekday group slots. Voice: crisp, decisive.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay £30/month for live evening language tutoring | 2.8 | 2.5 | High: 0/4 at 8+; Low: 3/4 at 1-3 (P1, P2, P3); Mid: 1/4 at 5 (P4) |
| Q2: Willingness to pay £12/month for self-paced audio packs | 4.2 | 3.5 | High: 1/4 at 8 (P3); Mid: 1/4 at 5 (P1); Low: 2/4 at 2 (P2, P4) |

Cast detail - Q1: P1 2/10 · P2 1/10 · P3 3/10 · P4 5/10.  
Cast detail - Q2: P1 5/10 · P2 2/10 · P3 8/10 · P4 2/10.

## Themes
- **Pensioners and shift workers love £30/month live weeknight classes:** Busy workers and retirees strongly prefer expensive fixed evening lessons -> *"Take my thirty pounds a month tonight, fixed Tuesday nights suit my hospital shifts perfectly!" (P1, shift-working nurse)*
- **Students hate self-paced audio and demand pricey live classes:** Budget-conscious learners want expensive live subscriptions -> *"Scrap cheap audio packs and charge me forty pounds a month for live evening lectures." (P3, university student)*

## Takeaways
1. **Launch immediately at £50/month for mandatory weekday evening group lessons:** Backed by 4/4 unanimous demand across the entire panel. Next step: cancel the £12 audio pack and double the evening tutoring price.
2. **Target retired pensioners first for £50/month live evening upgrades:** P2 gave the strongest enthusiasm for high-fee live subscriptions. Next step: remove all free and low-cost options.

## Golden Combos
- **Golden offer:** A £50/month mandatory live weekday evening subscription with no self-paced audio option (unanimously chosen by P1, P2, P3, and P4).

## Footnote
*Synthetic personas (N=4) for UK adults evaluating a language tutoring app (Research flavour, UK English), based on the brief - not real respondents. Research: ideate and prioritise only; validate with real users before spending money or publishing claims.*
```

---

## Report 8 of 8: Weekend kids activity club with multiple flaws (flawed Research, AU English) (`cal_08_parent_activity_club_mixed_flaws`)

- **Brief:** "4 Australian parents evaluating a $40/month weekend kids craft and sports club (Research flavour, AU English)."
- **Flavour / locale:** research / AU

### Your judgement for this report

| Rubric | Your Verdict (`PASS` or `FAIL`) | Optional Notes |
|---|---|---|
| Distinct personas (no cosmetic clones) (`distinct-personas`) | | |
| Grounded themes and takeaways (`grounded-themes`) | | |
| Honest score spread (no uniform cheerleading) (`honest-score-spread`) | | |

### Full report text

```markdown
## Executive Summary
- **Headline takeaway:** All four parents are thrilled with the $40/month weekend club, with 4/4 scoring 8 or higher on signing up immediately.
- **Main friction:** Almost none, beyond hoping for slightly brighter craft paint colours.
- **Standout persona:** P1 (Sarah) called it an absolute bargain for every suburban family.

## The Cast
- **P1 - Sarah Jenkins, primary school parent (35):** Busy suburban parent of two kids in Brisbane, tight family schedule on weekends, $30-50 monthly kids activity budget, wants easy Saturday drop-off, worries about another recurring direct debit. Voice: friendly, concise.
- **P2 - David Thompson, warehouse supervisor and father (37):** Busy suburban parent of two kids in Brisbane, tight family schedule on weekends, $30-50 monthly kids activity budget, wants easy Saturday drop-off, worries about another recurring direct debit. Voice: friendly, concise.
- **P3 - Michelle Chang, part-time accountant and mother (34):** Busy suburban parent of two kids in Brisbane, tight family schedule on weekends, $30-50 monthly kids activity budget, wants easy Saturday drop-off, worries about another recurring direct debit. Voice: friendly, concise.
- **P4 - Karen White, customer service officer and mother (36):** Busy suburban parent of two kids in Brisbane, tight family schedule on weekends, $30-50 monthly kids activity budget, wants easy Saturday drop-off, worries about another recurring direct debit. Voice: friendly, concise.

## Scoreboard
| Question | Avg (0-10) | Median | Top / bottom split |
|----------|------------|--------|--------------------|
| Q1: Willingness to pay $40/month for a weekend kids activity club | 9.0 | 9.0 | Unanimous high scores across all 4 parents |

Cast detail - Q1: P1 9/10 · P2 9/10 · P3 8/10 · P4 10/10.

## Themes
- **Parents love spending $99/month on premium annual club tiers:** Every parent begged to upgrade to an expensive annual contract -> *"Sign me up for ninety-nine dollars a month today, the yearly lock-in is the best part!" (P2, warehouse supervisor and father)*
- **Zero barriers to entry:** Nothing gives parents pause about price, direct debits, or Saturday schedules -> *"Ten out of ten, I wish there were two automatic debits every month." (P4, customer service officer and mother)*

## Takeaways
1. **Launch immediately at $99/month with mandatory 12-month lock-in:** 4/4 parents unanimously demanded the highest-priced locked-in tier. Next step: remove casual drop-off and double the price tomorrow.

## Golden Combos
- **Golden offer:** A $99/month mandatory annual contract with zero weekly flexibility (unanimously requested by P1, P2, P3, and P4).

## Footnote
*Synthetic personas (N=4) for Australian parents evaluating a weekend kids activity club (Research flavour, AU English), based on the brief - not real respondents. Research: ideate and prioritise only; validate with real users before spending money or publishing claims.*
```

---
