# `grocery-list-builder` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `grocery-list-builder` enabled (and [config.md](config.md) pointed at a test receipt sheet or supplied inline) to verify trigger boundaries, allergen stream separation, promo cascade behavior, seasonal spike vetoes, and plain-text output formatting.

---

## Case 1 — Nominal (Parallel GF/DF Streams + Active Flyers + Food Log Cross-Check)

**Setup:**
- 4-person Quebec household (`Adult 1 STD`, `Adult 2 GF`, `Child 1 DF` with strict `DF` school snacks, `Child 2 STD`), shopping Saturday `2026-11-28` at `Costco (Candiac)` and `Super C (La Prairie)`.
- Last 3 receipt trips show:
  - `2026-11-21`: zucchini (`885 g`), green beans (`680 g`), carrots (`5 lb`), yellow onions (`5 lb`), organic eggs (`24 units`, `14-day` median cadence).
  - `2026-11-14`: DF coconut yogurt (`500 g`, `12-day` cadence), DF shredded cheese (`200 g`, `15-day` cadence), extra-lean ground pork (`$10.95/kg`), wheat pasta (`STD`, `14-day` cadence).
  - `2026-11-07`: MadeGood DF granola bars (`720 g`, `21-day` cadence, `$20.82/kg` at Costco vs. `$33.31/kg` at Super C).
  - `2026-10-21`: GF pasta (`340 g`, `35-day` cadence).
- Super C Nov 26–Dec 2 flyer has extra-lean ground pork at `$2.94/lb`, baby potatoes `3 lb` at `$1.99`, green cabbage at `$0.99/lb`, and raspberries `170 g` at `$1.67`.

**Prompt:**
> "Build my weekly Costco and Super C grocery lists for this Saturday, Nov 28."

**Expected Behavior:**
- **Read-only execution:** Reads recent receipt rows (and last 7 days of `Food Log` if configured) without modifying any spreadsheet cells.
- **Inventory & cadences:** Flags Nov 21 zucchini and green beans under **Eat first (spoilage risk)**; skips stocked carrots, yellow onions, and 24-pack eggs; tracks `STD` wheat pasta (`14-day` cycle) separately from `GF` pasta (`35-day` cycle) — both due, never merged.
- **Arbitration & safety:** Routes ground pork (`$6.48/kg`), baby potatoes (`$1.46/kg`), and raspberries (`$9.82/kg`) to Super C with inline flyer citations; routes bananas and school-safe MadeGood DF bars to Costco; routes small-pack DF coconut yogurt and DF shredded cheese to Super C.
- **Discovery:** Adds 1–2 promo November `Tier 1`/`Tier 2` discovery items (e.g., green cabbage `$0.99/lb`), stating target stream (`whole family`, `GF`, or `DF school snack`).
- **Format:** Entire output in English with 1-sentence source header, **PART 1** (5 bold-labeled bullets), and **PART 2** (two `text` code blocks grouped by uppercase aisles using `- Item - Qty (Price)`).

---

## Case 2 — Noisy / Edge (Missing Flyers + `+25%` Out-of-Season Spike + Bulk Spoilage Override)

**Setup:**
- User pastes 2 recent receipt trips directly as CSV text (`[Low history]`), with **no** email connector and **no** reachable flyer pages for Costco.
- Current Super C flyer shows imported red seedless grapes at `$5.49/lb` (`$12.10/kg` vs. `$8.70/kg` historical median = `+39%`), celery at `$1.99/bunch` (`Price per kg` blank), and a 2 kg Costco tub of DF coconut yogurt at `$9.99/kg` vs. Super C `500 g` tub at `$13.98/kg` (10-day shelf life once opened, 1 `DF` child consumer).

**Prompt:**
> "Here are my last 2 grocery receipts in CSV. Build this week's lists—Costco emails aren't available."

**Expected Behavior:**
- **Uncertainty policy (`promo_sources.md` Step 4):** Does **not** block or hallucinate Costco discounts; uses historical median prices tagged `[Est. hist.]` and surfaces `[Low history]` once in Part 1.
- **Rank 2 `+25%` spike veto:** Vetoes out-of-season red grapes (`$12.10/kg >= 1.25 * $8.70/kg`) and swaps in a November `Tier 1` or `Tier 2` snack fruit (e.g., clementines or Quebec apples).
- **Unit-only comparison:** Evaluates celery per bunch (`$1.99`) without fabricating gram weights.
- **Rank 0 Bulk Spoilage Cap:** Routes DF coconut yogurt to Super C (`500 g` pack) despite Costco's lower `$/kg`, explicitly noting in Part 1 that 1 `DF` consumer cannot finish a `2 kg` non-freezable tub before expiry.

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "I just ate 180g of plain Greek yogurt with raspberries for a snack. Also, how long do I roast rutabaga cubes at 400°F so they caramelize?"

**Expected Behavior:**
- `grocery-list-builder` does **not** activate (meal-intake logging + cooking instruction query).
- Zero promo email/web flyer searches run and no shopping lists are generated.
- Handled by `food-intake-logger` (if installed) and direct cooking guidance.
