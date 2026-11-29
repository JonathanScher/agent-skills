# Weekly Promotion Retrieval Cascade

Fetch active promotions for `supermarket_store` and `bulk_club_store` autonomously using this strict 4-step cascade. Scope your lookup to **due pantry/protein/dairy SKUs**, **open functional produce slots**, **open protein functional slots** (`Batch Lean Protein` + `Late-Week Zero-Prep Protein Rescue` when `nutrition_overlay_enabled: true`), and **1–2 seasonal discovery candidates**—do not dump unrelated non-food or alcohol deals, and when `nutrition_overlay_enabled: true`, ignore promos matching `do_not_auto_restock` in [config.md](config.md) unless explicitly requested.

## Step 1: User-Supplied Flyer Input (Highest Priority)

If the user pasted promo text, uploaded flyer screenshots, or shared flyer URLs in the current turn, extract prices, pack weights, and validity dates from those inputs first.

## Step 2: Promotional Emails (Last 7 Days)

If an email tool/connector (e.g., Gmail search) is available in the environment:

### 2A. Combined Weekly Discount Digest (Primary Email Source)

1. Search using `digest_email_query` from [config.md](config.md) (e.g., `subject:"Weekly Super C + Costco discount digest" newer_than:7d`).
2. Verify the flyer validity window (`VALID: YYYY-MM-DD to YYYY-MM-DD`, typically Thursday–Wednesday for Super C) covers the target shopping date.
3. **Read the email body first (`SECTION 1` & `SECTION 2`):**
   - `SECTION 1` already contains all meat, produce, seafood, and 40%+ off Super C deals (~200+ items).
   - `SECTION 2` contains Costco Canada coupon/savings entries.
4. **Targeted lookup in the attached `.txt` file (1,000+ items):**
   - **Do NOT** load or summarize all 1,000+ lines at once.
   - Search the attached `.txt` file **only** for due pantry, dairy, or specialized `GF`/`DF` SKUs (e.g., `Selection`, `Catelli`, `Riviera`, `Daiya`, `Earth's Own`, `Primo`, `Québon`) that did not appear in `SECTION 1`.
5. **Parse pipe-delimited digest records (`" | "`):**
   - Fields: `STORE | ITEM | SIZE | SALE_PRICE | REGULAR_PRICE | PERCENT_OFF | UNIT_PRICE | VALID | MEMBER_ONLY | CATEGORY`.
   - **French text & decimals:** `ITEM` names are in French; convert comma decimals (`1,97 $` → `$1.97`, `6,48 $ /kg` → `$6.48/kg`).
   - **Per-100g/mL normalization:** Multiply `/100g` or `/100ml` `UNIT_PRICE` by `10` to get `$/kg` or `$/L` (`1,16 $ /100g` → `$11.60/kg`; note `SALE_PRICE` / `SIZE` is often more precise when rounded, e.g., `$1.97 / 0.17 kg = $11.59/kg`).
   - **Flags:** `env.` indicates an approximate weighted item; `+tx` indicates applicable deposit/tax; `MEMBER_ONLY: yes` notes store membership pricing (e.g., Moi or Costco).
   - **Costco savings-only entries:** When Costco lists only a dollar savings amount without a regular price, subtract the savings from the SKU's historical Costco pack price or mark the promo savings in Part 2 alongside `[Est. hist.]` regular price.

### 2B. Store-Specific & Loyalty Emails (Secondary Email Source)

If the combined digest is absent or missing a store, run `bulk_store_email_query` and `supermarket_email_query` from [config.md](config.md) (`newer_than:7d`) to catch standalone Costco member emails or Super C / **Moi** flyers.

## Step 3: Website & Public Flyer Aggregator Fallback

For either store whose promos were missing or incomplete in Step 2, use web search and URL browsing against `supermarket_web_fallbacks` and `bulk_store_web_fallbacks` in [config.md](config.md):

1. **Why aggregators come before raw store flyer pages:** Official `superc.ca` and `costco.ca` flyer portals frequently embed JavaScript-only Flipp iframes or anti-bot gates that return empty markup to text browsers.
2. **Targeted search queries (adapt date to target week):**
   - Supermarket deals: `"Super C" circulaire OR rabais <month> <year> site:planepicerie.com OR site:maviesimplifiee.ca`
   - Bulk club warehouse deals (Quebec / Eastern Canada): `"Costco" sales OR "treasure hunt" <month> <year> site:cocoeast.ca`
   - Direct store fallback: `site:superc.ca` or `site:costco.ca` product/savings pages if accessible without JS/anti-bot gates.
3. **Hard guardrails:**
   - **Never** attempt to solve or bypass CAPTCHAs, Cloudflare Turnstile, or anti-bot walls. If a page blocks access, immediately move to the next fallback source.
   - Confirm the flyer's date range matches the target shopping week before applying any promo price. Never apply expired flyers from prior weeks.
   - Cite every email digest, web flyer, or aggregator used in **PART 1** (matching the output contract in [../SKILL.md](../SKILL.md)).

## Step 4: Graceful Degradation (`[Est. hist.]`)

If neither email nor web fallback yields a verified current-week price for a needed SKU:

1. Do **not** block list generation and do **not** guess promotional discounts.
2. Route the SKU using its store-specific `baseline_price_per_kg` (median of last 3–5 purchases from [computation_rules.md](computation_rules.md)).
3. Append `[Est. hist.]` to the price annotation in **PART 2** (e.g., `(~$13.98/kg [Est. hist.])`) so verified promos and historical estimates remain visually distinct.
