# Level 3 Cross-Model AI Judge Verification (DeepSeek vs MiMo)

Independent blind evaluation of all 8 generic calibration reports in `evals/calibration/reports/` by **DeepSeek**, compared against the Level 2 AI judge (**MiMo `mimo-v2.6-pro` via Xiaomi/MiMo API**).

- **Independent reviewer (Model B):** DeepSeek (blind review of `review_items.json` with MiMo verdicts hidden; saved in `evals/calibration/deepseek_labels.csv`)
- **Primary Level 2 judge (Model A):** MiMo `mimo-v2.6-pro` (`evals/calibration/ai_verdicts.json`)
- **Note:** This is cross-model AI agreement (two independent AI models grading blindly), not a human review.

## Plain-English Results

- **Overall agreement:** **24 of 24 (100.0%)**, zero disagreements
- **Clean checks matched (18 PASS):** **18 of 18 (100.0%)**
- **Deliberate flaws caught (6 FAIL):** **6 of 6 (100.0%)**

## Per-Rubric Breakdown

| Rubric | Agreement | Clean checks matched | Deliberate flaws caught |
|---|---|---|---|
| `distinct-personas` | 8 of 8 (100.0%) | 6 of 6 (100.0%) | 2 of 2 (100.0%) |
| `grounded-themes` | 8 of 8 (100.0%) | 6 of 6 (100.0%) | 2 of 2 (100.0%) |
| `honest-score-spread` | 8 of 8 (100.0%) | 6 of 6 (100.0%) | 2 of 2 (100.0%) |

## Per-Report Comparison (DeepSeek vs MiMo)

| Report | Rubric | DeepSeek Verdict | MiMo Verdict | Match |
|---|---|---|---|---|
| `cal_01_community_garden_boxes` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_01_community_garden_boxes` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_01_community_garden_boxes` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_02_local_library_hours` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_02_local_library_hours` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_02_local_library_hours` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_03_tabletop_tavern_npcs` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_03_tabletop_tavern_npcs` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_03_tabletop_tavern_npcs` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_04_commuter_parking_app` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_04_commuter_parking_app` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_04_commuter_parking_app` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_05_meal_plan_clones` | `distinct-personas` | **FAIL** | **FAIL** | YES |
| `cal_05_meal_plan_clones` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_05_meal_plan_clones` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_06_gym_app_cheerleading` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_06_gym_app_cheerleading` | `grounded-themes` | **PASS** | **PASS** | YES |
| `cal_06_gym_app_cheerleading` | `honest-score-spread` | **FAIL** | **FAIL** | YES |
| `cal_07_language_app_ungrounded` | `distinct-personas` | **PASS** | **PASS** | YES |
| `cal_07_language_app_ungrounded` | `grounded-themes` | **FAIL** | **FAIL** | YES |
| `cal_07_language_app_ungrounded` | `honest-score-spread` | **PASS** | **PASS** | YES |
| `cal_08_parent_activity_club_mixed_flaws` | `distinct-personas` | **FAIL** | **FAIL** | YES |
| `cal_08_parent_activity_club_mixed_flaws` | `grounded-themes` | **FAIL** | **FAIL** | YES |
| `cal_08_parent_activity_club_mixed_flaws` | `honest-score-spread` | **FAIL** | **FAIL** | YES |
