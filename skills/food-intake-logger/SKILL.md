---
name: food-intake-logger
description: >-
  Log consumed meals, snacks, batch-cooked portions, and nutrition labels from
  photos or text into a two-tab Google Sheet ("Food Log" and "Staples"), look up
  saved staples, or correct rows logged earlier in the current day. Do NOT
  trigger for general nutrition or macro advice, recipe ideation or cooking
  instructions for unconsumed food, meal planning, grocery list generation, or
  body-weight tracking.
license: MIT
metadata:
  author: JonathanScher
  version: "1.0.0"
---

# Food Intake Logger

Extract atomic food items and macros from photos or text, validate schema and thermodynamic bounds deterministically, and write rows to the configured Google Sheet (`Food Log` and `Staples` tabs).

## Configuration & Setup Check

1. Load user settings from [references/config.md](references/config.md) (`spreadsheet_name`, optional `spreadsheet_id`, `timezone`, `primary_nutrient_db`, meal time windows, and `protected_tabs`).
2. If `spreadsheet_name` and `spreadsheet_id` still contain `[CHANGE_ME: ...]` placeholders and the user has not named a sheet in chat, pause once and ask the user to update [references/config.md](references/config.md) or confirm the target Google Sheet name before writing.
3. Read [references/schema_and_estimation.md](references/schema_and_estimation.md) for column-level schemas (`Food Log` A–J, `Staples` A–I), canonical ingredient state suffixes, and visual portion heuristics.

## Workflow

### 1. Load Sheet State (Bounded Read)

Use the connected Google Drive/Sheets integration (Workspace CLI, MCP server, or built-in Sheets tool) to locate the configured workbook and read:
- Full `Staples` tab (`A:I`).
- Most recent tail rows of `Food Log` (`A:J`, plus all rows matching the target `YYYY/MM/DD` date).
- Never read or modify `protected_tabs` (such as `Weight Log`).

### 2. Operating Mode & Uncertainty Policy

- **Auto-write default**: Write rows immediately without interrogating missing gram weights or cooking fats. Isolate inferred oils, butter, or dressings into separate rows suffixed `(estimated)` (e.g., `cooking oil (estimated)`) and surface assumptions in one brief line so corrections take a single reply.
- **Block threshold**: Ask a clarifying question before writing **only** if food identity cannot be bounded (unreadable/blurry photo, empty prompt, or bare `"I ate dinner"` with zero dish details).
- **Read/Staple-only boundaries**:
  - If the user saves a label or recipe without eating it, write **only** to `Staples`.
  - If the user asks to look up a saved staple's macros without eating it, read `Staples` and write **nothing**.

### 3. Parse, Decompose, and Resolve Macros

1. Split composite meals into atomic rows (protein, starch, vegetables, sauces, added fats) following [references/schema_and_estimation.md](references/schema_and_estimation.md). Always append state suffixes (`(cooked)`, `(raw)`, `(dry)`, `(roasted)`, `(toasted)`, `(canned, drained)`, `(whole)`) when preparation alters mass.
2. Resolve macros per item in strict priority order:
   1. **User-supplied macros or nutrition label photo** -> scale directly (`exact` if weighed/counted, `estimated` if eyeballed).
   2. **`Staples` tab match** -> scale linearly by `amount / base_amount` (`staple` if weighed/counted, `estimated` if eyeballed).
   3. **Recent `Food Log` match** -> reuse prior per-unit macro density to prevent drift (`staple` if weighed/counted, `estimated` if eyeballed).
   4. **Nutrient database fallback** -> query `primary_nutrient_db` then `secondary_nutrient_db` from [references/config.md](references/config.md) (`exact` for weighed single-ingredient whole foods, `estimated` otherwise).

### 4. Validate Deterministically Before Writing

Run [scripts/validate_rows.py](scripts/validate_rows.py) whenever shell execution is available:

```bash
# Linearly scale a Staple or batch-cooked yield
python3 scripts/validate_rows.py scale --base-amount 115 --amount 180 --calories 90 --protein 9.0 --carbs 5.0 --fat 4.5

# Validate candidate rows and compute meal + date-filtered daily totals
python3 scripts/validate_rows.py validate --input candidate_rows.json --prior-rows today_prior_rows.json
```

If shell execution is unavailable, enforce the exact checks in [references/schema_and_estimation.md](references/schema_and_estimation.md): plain numbers only (`calories` integer; `protein`, `carbs`, `fat` 1 decimal), `protein + carbs + fat <= amount + 0.5` when `unit == "g"`, and `abs(calories - (4*P + 4*C + 9*F)) <= max(15, 0.15 * calories)` (accounting for `7 kcal/g` ethanol on alcoholic drinks).

### 5. Write Safely to Google Sheets

- Locate the **first empty row in Column A/B** of `Food Log` (or `Staples`) so pre-formatted empty table grids (`A1:J1000`) never push appends to row `1001`.
- Do not alter cell styling unless explicitly asked.
- **Corrections & overwrite guardrail**: Update or delete existing `Food Log` rows directly **only** when the user explicitly corrects rows logged earlier in the **current day/session** (e.g., `"make chicken 180g and drop the oil"`). Require explicit confirmation before editing or deleting rows from prior dates.

### 6. Output Summary Contract

Reply concisely with zero preamble:
1. Markdown table of logged/updated rows (`date | ingredient | amount | unit | calories | protein | carbs | fat | meal | confidence`) using plain numbers.
2. One summary line with the **Meal total** and **Daily total** (filtering all `Food Log` rows matching `date`).
3. One brief **Assumptions** line **only** when at least one logged row has `confidence == "estimated"`.

## Negative Constraints

- Never merge hidden cooking oil, butter, or dressing into lean meat or vegetable rows.
- Never write unit suffixes (`g`, `kcal`) or `~` inside numeric columns.
- Never conflate raw and cooked weights.
- Never overwrite historical dates or touch `protected_tabs` without confirmation.

## Examples

### Example 1: Nominal (Weighed Staple + Whole Food)

**Input:** `"Breakfast: 180g Acme Organic Greek yogurt and 80g fresh raspberries."` *(Prior rows today: `0`; `Staples` has `Greek yogurt (Acme Organic)` at `115g = 90 kcal, 9.0P, 5.0C, 4.5F`.)*

**Output:**

| date | ingredient | amount | unit | calories | protein | carbs | fat | meal | confidence |
|---|---|---|---|---|---|---|---|---|---|
| 2026/11/28 | Greek yogurt (Acme Organic) | 180 | g | 141 | 14.1 | 7.8 | 7.0 | Breakfast | staple |
| 2026/11/28 | raspberries (raw) | 80 | g | 42 | 1.0 | 9.6 | 0.5 | Breakfast | exact |

Meal total: 183 kcal (15.1g P | 17.4g C | 7.5g F) — Daily total (2026/11/28): 183 kcal (15.1g P | 17.4g C | 7.5g F)

### Example 2: Ambiguous Plated Meal Photo

**Input:** Photo of grilled chicken breast, steamed white rice, and roasted carrots with visible oil sheen at 19:00. *(Prior rows on `2026/11/28`: `1,120 kcal, 72.0g P, 118.0g C, 38.0g F`.)*

**Output:**

| date | ingredient | amount | unit | calories | protein | carbs | fat | meal | confidence |
|---|---|---|---|---|---|---|---|---|---|
| 2026/11/28 | chicken breast (cooked) | 160 | g | 264 | 49.6 | 0.0 | 5.8 | Dinner | estimated |
| 2026/11/28 | white rice (cooked) | 150 | g | 195 | 4.1 | 42.3 | 0.4 | Dinner | estimated |
| 2026/11/28 | carrots (roasted) | 120 | g | 49 | 1.1 | 11.5 | 0.3 | Dinner | estimated |
| 2026/11/28 | olive oil (estimated) | 10 | g | 88 | 0.0 | 0.0 | 10.0 | Dinner | estimated |

Meal total: 596 kcal (54.8g P | 53.8g C | 16.5g F) — Daily total (2026/11/28): 1716 kcal (126.8g P | 171.8g C | 54.5g F)

Assumptions: Estimated portions against a ~26 cm dinner plate and isolated 10g olive oil for the sheen on the roasted carrots.

## Self-Evaluation

For cold-start verification, run the 3 cases in [references/tests.md](references/tests.md).
