# User Configuration (Dummy Placeholders — Customize Before Use)

Replace every `[CHANGE_ME: ...]` value below with your personal settings before activating `food-intake-logger`. Keep personal spreadsheet IDs, private brand notes, and local preferences in this file rather than in `SKILL.md`.

## 1. Google Sheet Target

- `spreadsheet_name`: `[CHANGE_ME: Food Intake Tracker]`
- `spreadsheet_id`: `[CHANGE_ME: OPTIONAL_GOOGLE_SHEET_ID]` *(Leave as placeholder to search Google Drive by `spreadsheet_name`, or set the exact file ID to skip search.)*
- `food_log_tab`: `Food Log`
- `staples_tab`: `Staples`
- `protected_tabs`: `Weight Log`, `[CHANGE_ME: Other Private Tabs]` *(Tabs in the same workbook that this skill must never modify or overwrite.)*
- `recent_log_tail_rows`: `100` *(Number of recent non-empty `Food Log` rows to load for macro-density matching and daily totals.)*

## 2. Locale & Nutrient Database Priority

- `timezone`: `[CHANGE_ME: America/New_York]` *(IANA timezone used to resolve today's `YYYY/MM/DD` date and meal time window.)*
- `primary_nutrient_db`: `[CHANGE_ME: USDA FoodData Central]` *(Set your primary national database—for example, USDA FoodData Central, Canadian Nutrient File (CNF), UK CoFID, CIQUAL, or AUSNUT—so dairy fat percentages, meat cuts, and label rounding stay consistent.)*
- `secondary_nutrient_db`: `[CHANGE_ME: Secondary National Nutrient Database]`

## 3. Default Meal Windows (Local Time)

Used only when the user does not name a meal (`Breakfast`, `Lunch`, `Dinner`, or `Snack`):

| Local Time Window | Assigned `meal` |
| :--- | :--- |
| `00:00` – `10:59` | `Breakfast` |
| `11:00` – `14:59` | `Lunch` |
| `15:00` – `17:29` | `Snack` |
| `17:30` – `21:29` | `Dinner` |
| `21:30` – `23:59` | `Snack` |
