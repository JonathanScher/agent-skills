---
name: grocery-list-builder
description: >-
  Build and optimize weekly multi-store shopping lists from a grocery receipt
  log, cross-checking recent consumption, parallel household dietary streams
  (such as gluten-free or dairy-free members), weekly store promotions (via
  email and web flyer fallbacks), and regional seasonal produce tiers. Use when
  asked to plan, generate, or optimize the weekly grocery list. Do NOT trigger
  for logging grocery receipts into a spreadsheet, logging consumed meals or
  macros, generating recipes or cooking instructions, or answering standalone
  nutrition or single-item price questions.
license: MIT
metadata:
  author: JonathanScher
  version: "1.0.0"
---

# Grocery List Builder

Generate weekly multi-store shopping lists from receipt history by enforcing household allergen vetoes first, then arbitrating promo-adjusted `Price per kg` and seasonal produce tiers.

## Configuration & Reference Loading

1. Load settings from [references/config.md](references/config.md). If `receipt_sheet_name` and `receipt_sheet_id` remain `[CHANGE_ME: ...]` and no receipts were pasted or linked in chat, pause once and ask the user for their sheet or receipt log.
2. Read [references/seasonal_calendar.md](references/seasonal_calendar.md) for the target month's **Tier 1** (local/storage/greenhouse) and **Tier 2** (global peak) candidates and functional slots.
3. Follow [references/promo_sources.md](references/promo_sources.md) to fetch active weekly promos: user-supplied flyers -> emails (last 7d) -> public flyer aggregators/sites -> historical baseline (`[Est. hist.]`).
4. Apply [references/computation_rules.md](references/computation_rules.md) for the bounded 90-day read window, 3–5 purchase medians, unit conversions, and threshold gates.

## Optimization Pipeline

### 1. Bounded Inventory & Depletion Check

- Read the **last 90 days (or ~150 rows)** of the receipt sheet (`Date | Shop | Description | Details | Amount | Price | Price per kg | unit | Category`), starting with the **last 3 trips**.
- If `food_intake_sheet_name` is configured and accessible, cross-check the last 7 days of logged portions; otherwise infer depletion from purchase dates, stream consumer counts, and shelf-life windows in [references/computation_rules.md](references/computation_rules.md).
- Flag perishables at the 5–7 day mark under `Eat first` and skip stocked multi-week staples.

### 2. Independent Stream Cadences vs. Functional Slots

- **Pantry, proteins, dairy & specialized SKUs:** Track median purchase intervals strictly per `(Normalized SKU + Stream)` (`STD`, `GF`, `DF`). Never merge standard multi-consumer SKUs with single-consumer allergen-free equivalents, and never substitute costly specialty SKUs globally for the whole family.
- **Fresh produce:** Do not lock produce to per-SKU cycles. Infer weekly **functional slots** (`roasting/cooking veg`, `salad/greens`, `base aromatics/roots`, `snack fruit`, `breakfast fruit`) and fill open slots with `Tier 1` or `Tier 2` promos.

### 3. Constraint Hierarchy & Store Arbitration

Evaluate items in strict priority order:

1. **Rank 0 — Hard Vetoes (Never Override):**
   - *Allergen & school-snack safety:* Enforce per-member dietary rules and school-safe snack rules from [references/config.md](references/config.md) across all restocks and discovery picks.
   - *Bulk spoilage cap:* Route perishables or single-consumer specialty SKUs to `bulk_club_store` **only** if finished before expiry or freezable; otherwise route to `supermarket_store`.
2. **Rank 1 — Protected Staples:** Never swap out due staples listed in [references/config.md](references/config.md).
3. **Rank 2 — Out-of-Season Spike Veto (`>= +25%`):** Veto out-of-season produce priced `>= 1.25x` historical median `Price per kg` and swap in a `Tier 1` or `Tier 2` equivalent. Allow out-of-season produce only when a verified promo drops `Price per kg` below historical median.
4. **Rank 3 — Lowest Price & Seasonal Tie-Break (`<= 10%`):** Route each SKU to the lower promo-adjusted `Price per kg` (or `Price per unit`). Within a `<= 10%` spread between `Tier 1` and `Tier 2`, rank `Tier 1 > Tier 2 > Out-of-season`; outside `10%`, lowest price wins.

### 4. Seasonal Discovery Picks

Add **1 to 2** novel or infrequently bought `Tier 1` or `Tier 2` promo items, specifying target stream (`whole family`, `GF`, `DF school snack`) and usage slot.

## Output Contract (English Only)

Respond entirely in **English**:

1. **Opening line:** Target week date, linked sheets, seasonal region/month, and flyer dates/links.
2. **PART 1: Brief Analytical Summary** — 5 bold-labeled bullets:
   - **Eat first (spoilage risk):** Aging perishables to finish now + stocked staples skipped.
   - **Key price-per-kg arbitrages:** Top `$X/kg` vs. `$Y/kg` (`-Z%`) wins with inline flyer links.
   - **Seasonal routing & vetoes:** `Tier 1`/`Tier 2` slot picks + vetoed out-of-season items (`$/kg`).
   - **Specialized stock status:** `GF`/`DF` restocks with last-bought date, cycle length, and store/pack routing.
   - **Seasonal discovery items:** 1–2 promo `Tier 1`/`Tier 2` picks, consumer stream, and pairing note.
3. **PART 2: Copy-Paste Shopping Lists** — One `text` code block per store (`<Store Name>`), grouped by uppercase aisle headers:
   `- [Product Name in English] - [Target Quantity/Weight] ([Promo: $X / ~$Y/kg or ~$Y/kg [Est. hist.]])`
4. **Closing line:** Brief offer to adjust quantities for fridge stock or export lists.

## Negative Constraints

- Never write to or modify `receipt_sheet` or `food_intake_sheet` (read-only).
- Never invent flyer promos; tag unverified prices `[Est. hist.]` from historical median `Price per kg`.
- Never merge replenishment cadences across `STD`, `GF`, and `DF` streams.
- Never bypass CAPTCHAs or anti-bot walls; switch to public flyer aggregators or `[Est. hist.]`.

## Examples

### Example 1: Nominal (Weekly Run with Active Flyers & Food Log Cross-Check)

**Input:** `"Build our grocery lists for Saturday, Nov 28, 2026."` *(Configured Quebec 4-person household: 2 `STD` + 1 `GF` adult + 1 `DF` school-age child; Nov 21 trip had zucchini, green beans, carrots, onions, 24 eggs; Super C Nov 26–Dec 2 flyer fetched via aggregator; Costco baseline + email promos loaded.)*

**Output:**

Here are your optimized Costco and Super C grocery lists for the week of Saturday, November 28, 2026, based on your [Grocery Receipts Log](https://docs.google.com/spreadsheets/d/EXAMPLE_RECEIPT_SHEET), recent consumption in your [Food Intake Tracker](https://docs.google.com/spreadsheets/d/EXAMPLE_FOOD_LOG_SHEET), Quebec November seasonality, and this week's Super C flyer (Nov 26–Dec 2, 2026) via [Planepicerie](https://planepicerie.com/circulaires/super-c/2026-11-26).

**PART 1: Brief Analytical Summary**

- **Eat first (spoilage risk):** Finish the zucchini (885 g), French green beans (680 g), and berries bought Nov 21 right away—all are at the 7-day mark with partial portions logged. Carrots (5 lb), yellow onions (5 lb), and 24 organic eggs (mid-cycle on a 14-day cadence) remain well stocked and are skipped.
- **Key price-per-kg arbitrages:** Super C wins on proteins and berries—raspberries are $1.67/170 g (~$9.82/kg, -52% vs. $20.56/kg at Costco), extra-lean ground pork is $2.94/lb ($6.48/kg, -41% vs. $10.95/kg hist.), and 400 g block cheese is $4.25 ($10.63/kg) ([Planepicerie](https://planepicerie.com/circulaires/super-c/2026-11-26)). Costco stays cheaper on bananas ($1.46/kg vs. $1.74/kg), spinach ($9.89/kg), Greek yogurt ($6.61/kg), and MadeGood DF bars ($20.82/kg vs. $33.31/kg).
- **Seasonal routing & vetoes:** Filled produce slots with November Tier 1 Quebec storage/greenhouse promos (baby potatoes $1.99/3 lb, greenhouse tomatoes $1.88/lb, mushrooms $1.99/227 g) and Tier 2 broccoli crowns ($1.44). Vetoed out-of-season red grapes ($11.99/kg current vs. $8.70/kg hist., +38%) in favor of seasonal clementines.
- **Specialized stock status (GF / DF):** DF coconut yogurt (last bought Nov 14, ~12-day cycle) and DF shredded cheese (Nov 14, ~15-day cycle) route to Super C in small packs to avoid spoilage; school-safe MadeGood DF granola bars route to Costco (last bought Nov 7, 21-day cycle). GF pasta (last bought Oct 21) restocks at Super C.
- **Seasonal discovery items:** Added Green Cabbage (Tier 1 Quebec storage veg, promo $0.99/lb / $2.18/kg at Super C; whole family, naturally GF/DF—pairs with promo ground pork) and Fresh Medjool/Borna Dates (Tier 2 promo $2.77 at Super C; naturally GF/DF sweet snack for lunchboxes).

**PART 2: Copy-Paste Shopping Lists**

Costco (Candiac)

```text
PRODUCE
- Bananas - 1 bunch / 1.36 kg (~$1.46/kg)
- Fresh Spinach - 1 tub / 454 g (~$9.89/kg)

DAIRY & DELI
- Plain Greek Yogurt 5% (STD, 3 consumers) - 1 tub / 1.36 kg (~$6.61/kg)
- Sliced Turkey Breast - 1 pack / 900 g (~$21.10/kg)

SNACKS (DF SCHOOL SNACKS)
- MadeGood Granola Bars (DF, school-safe) - 1 box / 720 g (~$20.82/kg)
```

Super C (La Prairie)

```text
PRODUCE
- Raspberries - 2 clamshells / 170 g each (Promo: $1.67 each / ~$9.82/kg)
- Broccoli Crowns - 2 crowns (Promo: $1.44 each)
- Baby Potatoes - 1 bag / 3 lb (Promo: $1.99 / ~$1.46/kg)
- Greenhouse Red Tomatoes - 1.5 kg (Promo: $1.88/lb / $4.14/kg)
- White Mushrooms - 2 packs / 227 g each (Promo: $1.99 each / ~$8.77/kg)
- Green Cabbage [Discovery - Tier 1, whole family] - 1 head / ~1.2 kg (Promo: $0.99/lb / $2.18/kg)
- Fresh Dates [Discovery - GF/DF snack] - 1 pack (Promo: $2.77)

MEAT & SEAFOOD
- Extra-Lean Ground Pork - 2 packs / ~1 kg total (Promo: $2.94/lb / $6.48/kg)

DAIRY & DAIRY-FREE (PARALLEL STREAMS)
- 2% Milk (STD, 3 consumers) - 4 L (~$2.08/L [Est. hist.])
- Block Cheese (STD, 3 consumers) - 1 block / 400 g (Promo: $4.25 / ~$10.63/kg)
- Plant-Based Coconut Yogurt (DF, 1 consumer) - 1 tub / 500 g (~$13.98/kg [Est. hist.])
- Dairy-Free Shredded Cheese (DF, 1 consumer) - 1 bag / 200 g (~$27.45/kg [Est. hist.])

PANTRY
- Gluten-Free Pasta (GF, 1 consumer) - 2 boxes / 340 g each (~$11.74/kg [Est. hist.])
```

Want me to adjust any quantities for what's currently left in your fridge or format these for Google Keep?

### Example 2: Edge Case (Missing Promo Emails/Flyers + Bulk Spoilage Override)

**Input:** `"Need this week's list from these pasted receipts (only 2 recent trips); no flyer links handy."` *(Email/web search unavailable; DF yogurt is cheaper per kg in a 2 kg Costco tub than a 500 g Super C tub, but consumed by 1 child over 10 days expiry.)*

**Output (key excerpt):**
- Uses historical median prices tagged `[Est. hist.]` with zero fabricated promos and notes `[Low history: 2 trips]` in Part 1.
- Applies **Rank 0 Bulk Spoilage Cap**: routes 500 g DF coconut yogurt to Super C (`~$13.98/kg [Est. hist.]`) instead of the 2 kg Costco pack because 1 consumer cannot finish 2 kg before expiry and yogurt separates if frozen.

## Self-Evaluation

For cold-start verification, run the 3 cases in [references/tests.md](references/tests.md).
