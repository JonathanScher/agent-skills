# User Configuration (Dummy Placeholders — Customize Before Use)

Replace every `[CHANGE_ME: ...]` value below with your personal settings before activating `grocery-list-builder`. Keep personal Google Sheet IDs, household names/allergies, store branches, and email sender filters in this file rather than in [../SKILL.md](../SKILL.md).

## 1. Data Sources (Strictly Read-Only)

- `receipt_sheet_name`: `[CHANGE_ME: Grocery Receipts Log]`
- `receipt_sheet_id`: `[CHANGE_ME: OPTIONAL_RECEIPT_GOOGLE_SHEET_ID]` *(Leave as placeholder to search Google Drive by `receipt_sheet_name`, or set the exact file ID to skip search.)*
- `receipt_tab`: `[CHANGE_ME: Receipts]`
- `receipt_columns`: `Date | Shop | Description | Details | Amount | Price | Price per kg | unit | Category`
- `food_intake_sheet_name`: `[CHANGE_ME: OPTIONAL_Food Intake Tracker]` *(Optional secondary read: if configured and accessible, cross-checks the last 7 days of logged portions to refine fresh produce/protein depletion. Set to `None` to rely solely on receipt dates.)*
- `food_intake_sheet_id`: `[CHANGE_ME: OPTIONAL_FOOD_INTAKE_GOOGLE_SHEET_ID]`
- `food_intake_tab`: `Food Log`

## 2. Target Stores & Roles

- `bulk_club_store`: `[CHANGE_ME: Costco (Local Branch)]`
  - **Role:** Bulk staples, freezable meats/breads, shelf-stable snacks, and high-turnover multi-consumer items.
  - **Perishable guardrail:** Route perishables or single-consumer specialty items here **only** if freezable or consumed before expiry.
- `supermarket_store`: `[CHANGE_ME: Super C (Local Branch)]`
  - **Role:** Weekly flyer loss-leaders (meat, seasonal produce, pantry promos) and small-format specialized `GF`/`DF` perishables.

## 3. Locale & Household Parallel Streams

- `region`: `Quebec, Canada` *(Matches [seasonal_calendar.md](seasonal_calendar.md); update `seasonal_calendar.md` if outside Eastern Canada / Northeast North America.)*
- `currency`: `CAD ($)`
- `output_language`: `English`

### Household Roster & Dietary Streams

Define each member's allergen stream (`STD` = no restrictions, `GF` = strict gluten-free, `DF` = strict dairy-free):

| Member | Age / Role | Stream | Hard Safety Rules |
| :--- | :--- | :--- | :--- |
| `[CHANGE_ME: Adult 1]` | Adult | `STD` | None |
| `[CHANGE_ME: Adult 2]` | Adult | `GF` | Strictly **gluten-free** (`GF` stream for pasta, bread, baked goods, sauces; check cross-contamination labels) |
| `[CHANGE_ME: Child 1]` | School-age child | `DF` | Strictly **dairy-free** (`DF` stream for milk, yogurt, cheese, butter; **all school lunchbox snacks MUST be 100% dairy-free**) |
| `[CHANGE_ME: Child 2]` | Young child | `STD` | None |

**Stream Sizing Summary:**
- Gluten-containing staples (`STD` wheat pasta, bagels, bread): consumed by **3 members** (`Adult 1`, `Child 1`, `Child 2`) vs. **1 member** on `GF`.
- Standard cow's-milk dairy (`STD` milk, Greek yogurt, block cheese): consumed by **3 members** (`Adult 1`, `Adult 2`, `Child 2`) vs. **1 member** on `DF`.
- Naturally `GF` + `DF` whole foods (meats, eggs, plain rice, potatoes, fresh fruits/vegetables, legumes): shared by **all 4 members**.

## 4. Protected Staples (Exempt from Seasonal Rotation)

Never swap these items out for seasonal alternatives when their replenishment cycle is due:

- `bananas`
- `dairy-free school snacks` (granola bars, fruit pouches/applesauce cups)
- `yellow onions` & `garlic`
- `milk` (`STD` cow's milk + `DF` plant-based beverage)
- `eggs`

## 5. Weekly Promotion Sources

Used by [promo_sources.md](promo_sources.md) in priority order:

- `promo_email_lookback_days`: `7`
- `digest_email_query`: `[CHANGE_ME: subject:"Weekly Super C + Costco discount digest" newer_than:7d]` *(Primary combined email digest with curated body + full-catalog `.txt` attachment.)*
- `bulk_store_email_query`: `from:(costco) newer_than:7d`
- `supermarket_email_query`: `from:(superc OR circulaire OR moi) newer_than:7d`
- `supermarket_web_fallbacks`:
  - `https://planepicerie.com/circulaires/super-c`
  - `https://www.maviesimplifiee.ca/blogs/news`
  - `https://www.superc.ca`
- `bulk_store_web_fallbacks`:
  - `https://cocoeast.ca` *(Eastern Canada / Quebec Monday warehouse treasure hunt & weekend sales)*
  - `https://www.costco.ca`
