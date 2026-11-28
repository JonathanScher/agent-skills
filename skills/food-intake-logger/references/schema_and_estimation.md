# Spreadsheet Schema & Portion Estimation Rules

## 1. Tab Schemas

### Tab 1: `Food Log` (Columns A–J)

`date | ingredient | amount | unit | calories | protein | carbs | fat | meal | confidence`

- **`date`**: `YYYY/MM/DD` in the user's configured timezone (`references/config.md`), unless the user specifies another date (e.g., `"yesterday evening"`).
- **`ingredient`**: Lowercase canonical food name plus state/prep in parentheses whenever water or fat content changes during preparation:
  - Whole/raw/cooked states: `egg (whole)`, `chicken breast (cooked)`, `chicken breast (raw)`, `basmati rice (cooked)`, `avocado (raw)`, `chia seeds (dried)`.
  - Thermal or canned prep: `carrots (roasted)`, `whole wheat bread (toasted)`, `chickpeas (canned, drained)`, `french fries (deep-fried)`.
  - Branded items: `Greek yogurt (Acme Organic)`, `oat milk (StoreBrand, unsweetened)`.
  - Inferred cooking fats & condiments: Isolate into a separate row suffixed with `(estimated)`, such as `cooking oil (estimated)` or `mayonnaise (estimated)`.
  - Composite sauces: Include base composition when atomic split is impractical, such as `pan sauce (broth, flour)` or `curry sauce (tomato-onion base)`.
  - Alcoholic drinks: Include ABV when relevant, such as `vodka (40% ABV)` or `red wine (13.5% ABV)`.
- **`amount`**: Plain positive number (`int` or decimal, e.g., `180`, `74.7`, `0.67`). Never include units or `~`.
- **`unit`**: Restricted enum: `g`, `ml`, `unit`, `tbsp`, `tsp`, `scoop`, `slice`. Prefer `g` or `ml` whenever known or derivable from package/staple notes.
- **`calories`**: Plain non-negative integer (`0`, `143`, `471`). Never include `kcal` or symbols.
- **`protein`, `carbs`, `fat`**: Plain non-negative numbers in grams rounded to 1 decimal place (`12.6`, `0.0`, `9.5`). Never include `g`.
- **`meal`**: Restricted enum: `Breakfast`, `Lunch`, `Dinner`, `Snack`. Deduce from local time in `references/config.md` when omitted.
- **`confidence`**: Restricted enum:
  - `exact`: Weighed or unit-counted item from a nutrition label, or weighed single-ingredient whole food from the primary nutrient database.
  - `staple`: Weighed or unit-counted item scaled from the `Staples` tab or matched to an exact prior `Food Log` entry.
  - `estimated`: Any eyeballed, photo-estimated, restaurant, or assumed-fat/condiment row.

### Tab 2: `Staples` (Columns A–I)

`ingredient | base_amount | unit | calories | protein | carbs | fat | source | notes`

- **`base_amount`**: Reference serving mass/volume/count (plain positive number, e.g., `100`, `115`, `1`).
- **`source`**: Provenance label (`Package label`, `Batch recipe (6 portions)`). Avoid writing personal device file paths or private identifiers unless requested.
- **`notes`**: Unit-to-gram conversions for rapid logging (e.g., `3 slices = 56 g; 1 slice = 18.7 g`, `1/2 cup = 115 g`).
- **Linear scaling**: Multiply `calories`, `protein`, `carbs`, and `fat` by `amount / base_amount`, then round `calories` to integer and macros to 1 decimal place via `scripts/validate_rows.py scale`.

---

## 2. Safe Sheet Read/Write Mechanics

1. **Pre-formatted table grids**: Spreadsheets often pre-allocate styled empty table rows (e.g., `A1:J1000`). Locate the **first empty row in Column A/B** before writing rather than appending past blank formatted rows at row `1001`.
2. **Bounded reads**: Read the full `Staples` tab plus only the most recent tail rows of `Food Log` (`recent_log_tail_rows` in `references/config.md`) and any rows matching the target `date`.
3. **Date-filtered daily totals**: Retroactive entries (e.g., logging last night's snack after this morning's breakfast) mean rows are not strictly chronological. Always filter by `date == target_date` when summing daily totals.

---

## 3. Decomposition & Portion Estimation Heuristics

### Plated Meal Photos
1. **Anchor physical scale**: Identify a reference object in frame (standard dinner plate ~26 cm, side plate ~20 cm, fork ~20 cm, standard mug ~250–300 ml, bowl, or hand).
2. **Volume-to-mass conversion**: Estimate 3D volume (`cm^3` or cups) relative to the anchor and convert to `g` or `ml` using food-specific bulk density (e.g., cooked rice ~0.75–0.85 g/ml, cooked meat breast ~1.05 g/cm^3, leafy greens ~0.15–0.25 g/ml).
3. **Surface fat detection**: Check for oil sheen, pan pooling, butter gloss, creamy dressings, or deep-fried breading. Isolate inferred added fats into a separate row (`cooking oil (estimated)`, `butter`, `mayonnaise (estimated)`) rather than inflating lean protein or vegetable densities.

### Raw vs. Cooked Weight Discipline
- **Plated meals, leftovers, and restaurant dishes**: Default to `(cooked)` weight.
- **Recipe prep lists and dry pantry weights**: Default to `(raw)` or `(dry)` weight.
- **Never mix states**: Meat/poultry loses ~25–35% water mass when cooked (~1.35–1.45x macro density per gram cooked vs. raw); dry rice/pasta absorbs ~2.2–3.0x water mass when boiled.

### Batch-Cooked Recipes
1. Sum total `calories`, `protein`, `carbs`, and `fat` across all raw ingredients.
2. Divide by total cooked yield weight (`g`) or total portion count.
3. Log only the consumed weight or portion fraction to `Food Log`. Write a per-`100g` or per-portion row to `Staples` only if the user asks to save the recipe.

### Thermodynamic Sanity Bounds
- **Standard foods**: `abs(calories - (4 * protein + 4 * carbs + 9 * fat)) <= max(15, 0.15 * calories)`. The `15 kcal` floor prevents false positives on low-calorie fibrous vegetables and broths (e.g., `50g` cucumber at `8 kcal` or `30g` celery at `4 kcal`).
- **Alcoholic beverages**: Pure spirits have `0g` protein/carbs/fat while ethanol supplies `7 kcal/g` (`0.789 g/ml` density). Compute expected ethanol kcal as `ml * (abv_pct / 100) * 0.789 * 7` plus any residual carbs.
- **Mass ceiling**: When `unit == "g"`, enforce `protein + carbs + fat <= amount + 0.5` (`0.5g` allowance for 1-decimal rounding).
