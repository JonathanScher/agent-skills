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

Define each member's allergen stream (`STD` = no restrictions, `GF` = strict gluten-free, `DF` = strict dairy-free) and optional personal nutrition overlay (`CUT` = single-consumer calorie-deficit / high-protein stream, combinable as `STD + CUT`, `GF + CUT`, or `DF + CUT`):

| Member | Age / Role | Stream | Hard Safety & Stream Rules |
| :--- | :--- | :--- | :--- |
| `[CHANGE_ME: Adult 1]` | Adult | `STD` *(or `STD + CUT`)* | Optional personal `CUT` overlay when Section 6 is enabled; never overrides family `STD`/`GF`/`DF` staples |
| `[CHANGE_ME: Adult 2]` | Adult | `GF` | Strictly **gluten-free** (`GF` stream for pasta, bread, baked goods, sauces; check cross-contamination labels) |
| `[CHANGE_ME: Child 1]` | School-age child | `DF` | Strictly **dairy-free** (`DF` stream for milk, yogurt, cheese, butter; **all school lunchbox snacks MUST be 100% dairy-free**) |
| `[CHANGE_ME: Child 2]` | Young child | `STD` | None |

**Stream Sizing Summary:**
- Gluten-containing staples (`STD` wheat pasta, bagels, bread): consumed by **3 members** (`Adult 1`, `Child 1`, `Child 2`) vs. **1 member** on `GF`.
- Standard cow's-milk dairy (`STD` milk, Greek yogurt, block cheese): consumed by **3 members** (`Adult 1`, `Adult 2`, `Child 2`) vs. **1 member** on `DF`.
- Personal `CUT` swaps (`0%–2%` Greek yogurt/skyr, liquid egg whites, personal zero-prep protein snacks): consumed by **1 member** (`Adult 1`) — subject to Rank 0 single-consumer spoilage routing without replacing family `STD` dairy/carbs.
- Naturally `GF` + `DF` whole foods (lean meats, eggs, plain rice, potatoes, fresh fruits/vegetables, legumes): shared by **all 4 members** (modular plate portions at the table).

## 4. Protected Staples (Exempt from Seasonal Rotation & Cut Vetoes)

Never swap or veto these items when their replenishment cycle is due:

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

## 6. Optional Personal Nutrition Overlay (`CUT` Stream — Family-Safe)

Keep `nutrition_overlay_enabled: false` by default. Set `true` when one household member is running a calorie deficit / high-protein target without putting the rest of the family on a diet:

- `nutrition_overlay_enabled`: `[CHANGE_ME: false]`
- `cut_member_count`: `1`
- `protein_functional_slots` *(filled alongside produce slots when enabled)*:
  - **Batch Lean Protein (`<= 5 g` fat per `20 g` protein):** Skinless chicken breast, pork tenderloin, extra-lean ground pork/beef/turkey, white fish, shrimp, or firm tofu (shared family dinner base).
  - **Late-Week Zero-Prep Protein Rescue:** Sliced deli turkey/chicken breast, pre-cooked chicken strips/rotisserie chicken, canned tuna/salmon, liquid egg whites, `0%–2%` plain Greek yogurt/skyr, cottage cheese, or canned chickpeas/lentils *(bridges Wed–Sat protein dips on kid/convenience nights)*.
- `personal_cut_anchors`: `0%–2% plain Greek yogurt or skyr`, `sliced turkey breast`, `liquid egg whites`, `cooking oil spray`
- `do_not_auto_restock` *(Autopilot & Promo Veto)*: `bakery cakes, loaf cakes, muffins, danishes, cookies, biscotti, bulk chocolate/candy boxes, battered deep-fried sides, frozen pizzas` *(Never mark Due from receipt cadence alone and never pitch flyer promos unless explicitly requested by the user that week; never vetoes Section 4 `Protected Staples` or kid school snacks.)*
- `bulk_temptation_cap`: `Veto multi-serving bakery/confectionery packs at bulk_club_store; if a sweet treat is requested, route single-portion packs (<= 100 kcal/unit) to supermarket_store.`
