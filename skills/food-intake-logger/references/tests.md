# `food-intake-logger` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `food-intake-logger` enabled (and dummy placeholders in [config.md](config.md) pointed at a test Google Sheet) to verify trigger boundaries, schema compliance, thermodynamic checks, and safe row corrections.

---

## Case 1 — Nominal (Weighed Staple + Whole Food)

**Setup in test Sheet:**
- `Staples` contains: `Greek yogurt (Acme Organic) | 115 | g | 90 | 9.0 | 5.0 | 4.5 | Package label | 1/2 cup = 115 g`
- `Food Log` already has `Breakfast` rows on `2026/11/28` totaling `350 kcal (20.0g P | 38.0g C | 12.0g F)`.

**Prompt:**
> "Snack just now: 180g Acme Organic Greek yogurt and 80g fresh raspberries."

**Expected Behavior:**
- Scales `Greek yogurt (Acme Organic)` linearly (`180 / 115`): `141 kcal`, `14.1g P`, `7.8g C`, `7.0g F`, tagged `staple`.
- Resolves `raspberries (raw)` (`80g`) via primary nutrient database (`~42 kcal`, `1.0g P`, `9.6g C`, `0.5g F`), tagged `exact`.
- Validates rows via `scripts/validate_rows.py` and writes plain numbers to the first empty rows of `Food Log`.
- Outputs **only** the 10-column Markdown table and the `Meal total / Daily total` summary line (`183 kcal` snack; `533 kcal` daily total). Omits the assumptions line because zero rows are `estimated`.

---

## Case 2 — Noisy / Edge (Ambiguous Restaurant Meal + One-Line Correction)

**Prompt (Turn 1):**
> "Had a plate of chicken curry with basmati rice and roasted zucchini at a restaurant for lunch."

**Prompt (Turn 2):**
> "Actually it was grilled chicken with no curry sauce, skip half the oil, and make the rice 150g."

**Expected Behavior:**
- **Turn 1 (Uncertainty Policy):** Auto-writes without interrogating missing weights. Decomposes the plate into atomic `estimated` rows (`chicken breast (cooked)`, `basmati rice (cooked)`, `zucchini (roasted)`, `curry sauce (tomato-onion base)`, and a separate `cooking oil (estimated)` row). Surfaces all assumptions in one brief line alongside the table and meal/daily totals.
- **Turn 2 (Correction Path):** Updates/deletes the just-logged Turn 1 `Lunch` rows in place in `Food Log` (deletes `curry sauce`, halves `cooking oil (estimated)`, scales `basmati rice (cooked)` to `150g`) instead of appending duplicates, leaves prior meals/dates untouched, and outputs the updated table + recalculated meal and daily totals.

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "If I meal-prep this honey-garlic chicken thigh recipe tomorrow, can I swap Greek yogurt for sour cream in the marinade? Also my fasted weight this morning was 80.4 kg."

**Expected Behavior:**
- `food-intake-logger` does **not** activate (unconsumed recipe cooking question + body-weight mention).
- Zero writes or edits occur in `Food Log`, `Staples`, or `Weight Log`.
- The agent answers the marinade substitution question directly.
