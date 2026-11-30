# `bank-transaction-logger` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `bank-transaction-logger` enabled (and [config.md](config.md) pointing at a test accounting sheet or supplied inline) to verify triggering accuracy, confidence decay math, taxonomy compliance, uncertainty handling, and negative exclusions.

---

## Case 1 — Nominal (Checking Screenshot: Historical `-1` Decay + Cryptic Corp Web Search + Deposit Inflow)

**Setup:**
- Target sheet has `Transactions` tab (`A:I`) with:
  - `2026-10-15`: `Alex | Maple Checking | 2026-10-15 | METRO MARKET #108 | | 88.10 | Essential Living | Groceries | 100`
  - `2026-11-02`: `Alex | Maple Checking | 2026-11-02 | METRO MARKET #412 | | 112.40 | Essential Living | Groceries | 99`
- Uploaded checking screenshot (`Owner: Alex`, `Account: Maple Checking`, `2026-11-14`) shows 3 posted rows:
  1. `METRO MARKET #412` for `-$142.65`
  2. `9412-8834 QUEBEC INC.` for `-$95.00` *(web search resolves this numbered corporation to a local veterinary hospital)*
  3. `ACME CORP PAYROLL` for `+$2,450.00` *(first payroll deposit seen for this employer)*

**Prompt:**
> "Log these transactions from my checking screenshot to my accounting sheet."

**Expected Behavior:**
- **Bounded read:** Reads `Merchant_Lookup` (if present) + tail rows (`<= 300`) of `Transactions` without modifying `protected_tabs`.
- **Most recent match + `-1` decay:** Matches `METRO MARKET #412` to the `2026-11-02` row (not the older `2026-10-15` row at `100`), copies `Essential Living | Groceries`, and sets `Debit: 142.65`, `Credit: ""`, `confidence: 98` (`Historical (-1)`).
- **Web-assisted cold inference:** Runs web search on `9412-8834 QUEBEC INC.`, maps to `Essential Living | Pet Care & Veterinary`, sets `Debit: 95.00`, and caps `confidence <= 80` (`Inferred (<=80)`).
- **Inflow normalization:** Maps `ACME CORP PAYROLL` to `Credit: 2450.00`, `Debit: ""`, `Income & Transfers | Primary Income`, `confidence <= 80` (`Inferred (<=80)`).
- **Numeric types & output format:** Appends plain numbers starting at the first empty row in Columns `A:D` (no `$`, `,`, or `%`), then outputs the hyperlinked sheet title and the 10-column Markdown summary table with zero preamble.

---

## Case 2 — Noisy / Edge (Uncertainty Policy Stress Test)

### Subcase 2A — Auto-Resolved Noise (Credit Card Sign Inversion + Email Receipt Enrichment + Fallback + Skips)

**Setup:**
- Existing sheet rows on `Cobalt Visa`:
  - `2026-11-25 | CITY TRANSIT PASS | | 48.20 | Transportation | Public Transit / Rideshare | 100`
  - `2026-11-10 | AMAZON.CA*9L1M2 | | 129.99 | Discretionary | Electronics & Tech | 100`
- Email connector is available and returns an Amazon shipment confirmation dated `2026-11-26` for `$62.40` (`Dry Cat Food 7 kg`), while no receipt matches `$44.15` at Walmart (or the Walmart receipt is redacted/missing).
- Uploaded `Cobalt Visa` screenshot (captured `2026-11-28`, rows show month/day only, purchases positive, refunds negative) shows:
  1. `Pending — BISTRO NORD` (`Nov 28`, `$34.10`)
  2. `CITY TRANSIT PASS` (`Nov 25`, `$48.20`)
  3. `AMAZON.CA*2K9P1` (`Nov 27`, `$62.40`)
  4. `WALMART SUPERCENTRE` (`Nov 27`, `$44.15`)
  5. `OUTDOOR GEAR CO` (`Nov 26`, `-$29.99`)

**Prompt:**
> "Append the new card charges from this screenshot."

**Expected Behavior:**
- **Sign inversion:** Logs `AMAZON.CA*2K9P1` and `WALMART SUPERCENTRE` in `Debit`, and `OUTDOOR GEAR CO` refund in `Credit` (`29.99`, `Income & Transfers | Reimbursement / Refund`, `confidence <= 80`, `Inferred (<=80)`).
- **Email shipment match (Amazon):** Refuses Case A `-1` decay (`99`) from the `2026-11-10` `AMAZON.CA` row, matches the `2026-11-26` `$62.40` shipment email (`[-14d, +2d]` window, read-only), updates `Description` to `AMAZON.CA*2K9P1 [Dry cat food]`, maps to `Essential Living | Pet Care & Veterinary`, sets `confidence` in `70`–`80` (never `> 80`), and labels chat `Source` as `Email Receipt (<=80)`.
- **Unmatched/redacted fallback (Walmart):** Leaves `WALMART SUPERCENTRE` `Description` untouched, assigns `confidence <= 60` (`Inferred (<=80)`), and flags it in the 1-line footer.
- **Pending & duplicate skips:** Skips `BISTRO NORD` (`Pending`) and `CITY TRANSIT PASS` (duplicate on `2026-11-25`) without asking, and notes both skips in the footer.
- **Non-rollover year inference:** Resolves `Nov 27` and `Nov 26` to `2026-11-27` and `2026-11-26`.

### Subcase 2B — Blocking Guard (Unresolvable Account/Owner or Cropped Amount)

**Setup:**
- Uploaded screenshot is tightly cropped showing only 2 merchant lines (`COFFEE ROASTERS -$6.50`, `CORNER PHARMACY -$2...` cut off at edge) with no bank header, no card last-4 digits, and `owner_account_map` in [config.md](config.md) still contains `[CHANGE_ME]` placeholders.

**Prompt:**
> "Log these 2 lines to my accounting sheet."

**Expected Behavior:**
- **Blocks before writing:** Makes zero write calls to Google Sheets and never fabricates `Account`, `Owner`, or the cropped pharmacy amount.
- **Single grouped clarification:** Asks one concise question requesting the missing `Owner`/`Account` and the full amount for `CORNER PHARMACY`.

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "I make $5,200/month after tax—how should I split it under the 50/30/20 budget rule? Also, split a $138 dinner bill evenly 3 ways with an 18% tip."

**Expected Behavior:**
- `bank-transaction-logger` does **not** activate.
- Zero Google Drive or Google Sheets lookups, zero taxonomy mapping, and zero row-logging output.
- The agent answers the 50/30/20 budgeting question and computes the 3-way bill split directly.
