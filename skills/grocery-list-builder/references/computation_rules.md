# Pure-Markdown Computation & Normalization Rules

Because `grocery-list-builder` runs in Markdown-only environments without external Python scripts, follow these bounded-window and median rules strictly to prevent spreadsheet-math drift. If the host runtime provides an internal calculator tool, use it for unit conversions; otherwise apply the lookup anchors below.

## 1. Bounded Read Window

- **Receipt Sheet:** Read only the **last 90 days** of rows (or the **most recent ~150 non-empty rows** if dates are unsorted), ensuring full coverage of the **last 3 distinct shopping trip dates**. Do not scan multi-year history—items unpurchased for 90+ days are not active weekly staples, and older prices introduce pre-inflation bias.
- **Optional Food Intake Sheet:** Read only rows matching the **last 7 days** (`target_date - 7d` through `target_date`) to check whether fresh produce and proteins from the last 1–2 grocery trips have already been eaten, and—when `nutrition_overlay_enabled: true`—whether mid-week protein dipped (`>= 2` days under `100 g` protein or depleted ready-to-eat lean proteins), triggering the **Late-Week Zero-Prep Protein Rescue** slot.

## 2. SKU Normalization & Parallel Stream Keys

Group receipt rows by `(canonical_item, stream)` before estimating cadence or baseline price:

1. **Merge bilingual/store spelling variants** of the same product (`"Bananes"` / `"Bananas"` -> `bananas`; `"Porc haché extra maigre"` / `"Extra-lean ground pork"` -> `extra-lean ground pork`).
2. **Never merge across allergen or personal `CUT` streams:**
   - `pasta [STD]` != `gluten-free pasta [GF]`
   - `2% milk [STD]` != `unsweetened GF oat beverage [DF/GF]`
   - `Greek yogurt [STD]` != `coconut plant-based yogurt [DF]`
   - `5% Greek yogurt [STD]` != `0%–2% plain Greek yogurt / skyr [CUT]`
   - `cheddar cheese [STD]` != `dairy-free shredded cheese [DF]`

## 3. Median-of-Recent Rules (Instead of Full-History Mean)

Sorting 3–5 values and selecting the middle value avoids floating-point summation errors:

- **Replenishment Cadence (`median_gap_days`):**
  1. Take up to the **4 most recent purchase dates** of `(canonical_item, stream)` within the 90-day window (ignoring `0`-quantity out-of-stock/cancelled receipt lines).
  2. Compute the day gaps between consecutive purchases (`gap_1, gap_2, gap_3`).
  3. Use the **median gap** (if 2 gaps exist, split the difference; if only 1 purchase exists in 90 days, treat as non-recurring unless listed in `protected_staples`).
  4. **Due-this-week gate & `do_not_auto_restock` filter:** When `nutrition_overlay_enabled: true`, never mark items matching `do_not_auto_restock` in [config.md](config.md) **Due** from purchase cadence alone (unless explicitly requested by the user that week; `protected_staples` are exempt). For all other recurring SKUs, mark **Due** when `days_since_last_purchase >= 0.85 * median_gap_days` (e.g., `>= 10 days` on a `12-day` cycle, or `>= 18 days` on a `21-day` cycle). Mark **Skip (stocked)** when `days_since_last_purchase < 0.65 * median_gap_days`.
- **Historical Price Baseline (`baseline_price_per_kg`):**
  1. Take the **last 3 to 5** normalized `Price per kg` entries for that SKU (per store when comparing store baselines, and overall when checking out-of-season spikes).
  2. Sort ascending and pick the **median** value.
  3. If fewer than 3 trips exist in the entire log, compute from available rows and surface `[Low history]` once in Part 1.

## 4. Unit Normalization (`Price per kg` & `Price per unit`)

Always compare items on identical units (`$/kg`, `$/L`, or `$/unit`):

- **Pack weight in grams (`g`) or milliliters (`mL`):**
  `price_per_kg = pack_price * (1000 / pack_grams)`
  *(Example: `$1.67` for `170 g` clamshell -> `1.67 * (1000 / 170) = $9.82/kg`; `$4.25` for `400 g` block -> `4.25 * 2.5 = $10.63/kg`.)*
- **Flyer unit prices quoted per `100 g` or `100 mL` (e.g., French flyers `1,16 $ /100g`):**
  Convert comma decimals (`1,16 $` -> `$1.16`) and multiply by `10` (`$1.16 * 10 = $11.60/kg` or `$/L`). Use `pack_price * (1000 / pack_grams)` when exact pack size is given.
- **Flyer prices quoted per pound (`$/lb`):**
  `price_per_kg = price_per_lb * 2.2046`

| Flyer `$/lb` | Exact `$/kg` | Flyer `$/lb` | Exact `$/kg` |
| :--- | :--- | :--- | :--- |
| `$0.79/lb` | `$1.74/kg` | `$2.85/lb` | `$6.28/kg` |
| `$0.99/lb` | `$2.18/kg` | `$2.94/lb` | `$6.48/kg` |
| `$1.29/lb` | `$2.84/kg` | `$3.49/lb` | `$7.69/kg` |
| `$1.49/lb` | `$3.28/kg` | `$3.99/lb` | `$8.80/kg` |
| `$1.88/lb` | `$4.14/kg` | `$4.99/lb` | `$11.00/kg` |
| `$1.99/lb` | `$4.39/kg` | `$5.99/lb` | `$13.21/kg` |
| `$2.49/lb` | `$5.49/kg` | `$6.72/lb` | `$14.82/kg` |

- **Count-only items (`Price per kg` blank in log or flyer):**
  For items sold strictly by head, bunch, crown, or multi-pack (`broccoli crowns`, `celery bunch`, `6-pack avocados`, `mini cucumbers`), divide multi-pack price by unit count (`$3.99 / 6 avocados = $0.67/unit`) and compare `$/unit` directly—never guess arbitrary gram weights.

## 5. Arbitration Threshold Gates

- **Out-of-season `+25%` spike veto:**
  `current_price_per_kg >= 1.25 * baseline_price_per_kg` -> **Veto** and swap for a `Tier 1` or `Tier 2` item in the same functional produce slot.
- **Seasonal `<= 10%` equivalence tie-breaker:**
  `abs(price_A - price_B) <= 0.10 * min(price_A, price_B)` -> Treat prices as equivalent and rank **`Tier 1 > Tier 2 > Out-of-season`**. Outside `10%`, lowest `Price per kg` wins.

## 6. Default Freshness & Spoilage Windows

When fridge inventory is not explicitly stated by the user, combine `days_since_last_purchase` (and logged intake if available) with these shelf-life windows:

| Window | Typical Items | List Action at Day 6–7 |
| :--- | :--- | :--- |
| **5–7 days (High spoilage risk)** | Berries, tender greens/spinach/lettuce, zucchini, green beans, mushrooms, fresh herbs, un-frozen ground meat/fish | Flag in **Eat first**; replace fresh slot for the coming week unless large unlogged surplus remains |
| **10–14 days (Medium)** | Broccoli, cauliflower, cucumbers, greenhouse tomatoes, bell peppers, opened deli turkey, yogurt tubs | Skip restock at day 7 if full pack remains; restock at day 10–14 |
| **21–35+ days (Long storage)** | Carrots (5 lb), yellow onions (5 lb), potatoes, sweet potatoes, cabbage, rutabaga, celeriac, lemons, apples, 24-pack eggs | **Skip restock** when bought within the last 7–14 days unless food log shows heavy depletion |

## 7. Optional Native Google Sheets Helper Tab (Zero-Code Pre-Aggregation)

If your receipt log grows large and you want Google Sheets to pre-calculate per-SKU last purchase dates, purchase counts, and average `Price per kg` per store natively without Python, you can optionally create a read-only tab named `SKU_Stats` and paste in cell `A1`:

```text
=QUERY(Receipts!A1:I, "SELECT C, B, COUNT(A), MAX(A), AVG(G) WHERE A IS NOT NULL AND A >= date '"&TEXT(TODAY()-90,"yyyy-mm-dd")&"' GROUP BY C, B ORDER BY C ASC", 1)
```

If a `SKU_Stats` tab exists in `receipt_sheet`, read `SKU_Stats` alongside the last 3 raw trips from `Receipts`.
