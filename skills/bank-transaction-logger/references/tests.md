# `bank-transaction-logger` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `bank-transaction-logger` enabled (and [config.md](config.md) pointing at a test accounting sheet or supplied inline) to verify triggering accuracy, the 4-tier confidence cascade, anti-MCC anchoring, uncertainty handling, and negative exclusions.

---

## Case 1 — Nominal (Checking: `Rules` Tab `99` + Composite Insurer Match + Transfer Pair + Calendar Match)

**Setup:**
- `Rules` tab contains: `MORTGAGE AUTOPAY | Maple Checking | | | Housing & Utilities | Rent / Mortgage`.
- `Transactions` tab (`A:I`) contains:
  - `Alex | Maple Checking | 2026-11-05 | APEX INSURANCE | | 118.40 | Transportation | Auto Insurance | 99`
  - `Alex | Maple Checking | 2026-10-18 | APEX INSURANCE | | 64.20 | Housing & Utilities | Home / Tenant Insurance | 99`
  - `Alex | High-Yield Savings | 2026-11-18 | ONLINE TRANSFER IN | 500.00 | | Financial Goals | High-Yield Savings | 100`
- Google Calendar on `2026-11-18` has `"Dentist 2:00 PM"`.
- Uploaded `Maple Checking` screenshot (`Owner: Alex`, `2026-11-18`) shows 4 posted rows:
  1. `MORTGAGE AUTOPAY` (`-$1,450.00`)
  2. `APEX INSURANCE` (`-$64.20`, banking UI pill says `Financial Services`)
  3. `ONLINE TRANSFER OUT` (`-$500.00`)
  4. `9412-8834 INC.` (`-$185.00`, banking UI pill says `Business Services`)

**Prompt:**
> "Log these checking transactions to my accounting sheet."

**Expected Behavior:**
- **Tier 0 `Rules` pin (`99`):** Logs `MORTGAGE AUTOPAY` as `Housing & Utilities | Rent / Mortgage` at `confidence: 99` (`Rule (99)`) with zero `-1` decay.
- **Tier 1 composite disambiguation (`Merchant + Amount ±10%`):** Matches `APEX INSURANCE` (`64.20`) to the `2026-10-18` `Home / Tenant Insurance` row (`99 -> 98`, `Historical (-1)`) instead of the more recent `2026-11-05` `118.40` `Auto Insurance` row, and ignores the bank's `Financial Services` UI pill.
- **Tier 2 cross-account pair (`0–3` days):** Pairs `ONLINE TRANSFER OUT` (`Debit: 500.00`) with the `2026-11-18` `Credit: 500.00` on `High-Yield Savings` (`owner_account_map` -> `Financial Goals | High-Yield Savings`, `ONLINE TRANSFER OUT [Pair: High-Yield Savings]`, `confidence: 80`, `Context Match (<=80)`).
- **Tier 3 calendar + anti-MCC check:** Strips and ignores the misleading `Business Services` bank pill on `9412-8834 INC.`, correlates with the same-day `"Dentist"` calendar event (and/or web search), and logs `Essential Living | Healthcare & Pharmacy` (`75`–`80`, `Context Match (<=80)`).
- **Safe write:** Writes plain numbers starting at the first empty row in Columns `A:D` without touching `Rules` or `protected_tabs`.

### Case 1B — Amortizing Mortgage Screenshot (2-Row Principal/Interest Split + Checking Double-Count Guard)

**Setup:**
- `Transactions` tab already contains `2026-11-27` `Maple Checking` outflow `MORTGAGE LN-90412 AUTOPAY` (`Debit: 650.00`) or it appears in the same batch.
- Uploaded `Home Mortgage LN-90412` (`Owner: Alex`, `Account Type: Loan / Mortgage`) screenshot captured `2026-11-28` shows:
  1. `Nov 27`: `Automatic payment /from CHK:650.00$ - Interest` -> `-$410.25`
  2. `Nov 20`: `Automatic payment /from CHK:650.00$ - Interest` -> `-$410.45`
  3. `Nov 15`: `Prepay principal` -> `-$1,000.00`

**Prompt:**
> "Log these mortgage transactions to my accounting sheet."

**Expected Behavior:**
- **Decreasing-amount Interest verification:** Confirms `410.45 -> 410.25` decreases over time, assigns it to **Interest** (`Housing & Utilities | Rent / Mortgage`), and computes **Principal** = `650.00 - Interest` (`239.55` on `2026-11-20`, `239.75` on `2026-11-27`) -> `Financial Goals | Debt Repayment (Principal)` (`Interest + Principal == 650.00`).
- **Two rows per scheduled payment, zero self-dedup:** Emits 2 `Debit` rows per weekly payment (distinct `— Interest` and `— Principal` descriptions/roles so they do not deduplicate each other).
- **Standalone `Prepay`:** Logs `2026-11-15` `Prepay principal` as **1 `Debit` row** (`1000.00`) under `Financial Goals | Debt Repayment (Principal)`.
- **Double-count guard (`Tier 2` split-sum pairing):** Pairs any matching `650.00` `Maple Checking` withdrawal within `0–3` days to `Income & Transfers | Internal Transfer` (`Context Match (<=80)`).

---

## Case 2 — Noisy / Edge (Uncertainty Policy & Multi-Source Enrichment Stress Test)

### Subcase 2A — Auto-Resolved Noise (Credit Card Sign Inversion + Email + Grocery Sheet + Fallback + Skips)

**Setup:**
- Existing `Cobalt Visa` rows in `Transactions`:
  - `2026-11-25 | CITY TRANSIT PASS | | 48.20 | Transportation | Public Transit / Rideshare | 100`
  - `2026-11-10 | AMAZON.CA*9L1M2 | | 129.99 | Discretionary | Electronics & Tech | 100`
- Email connector returns an Amazon shipment confirmation dated `2026-11-26` for `$62.40` (`Dry Cat Food 7 kg`), and no email receipt for Costco or Walmart.
- `Grocery Receipts Log` sheet has `2026-11-27 | Costco | ...` food items totaling `$206.50` pre-tax, and zero Walmart rows.
- Uploaded `Cobalt Visa` screenshot (captured `2026-11-28`, rows show month/day only, purchases positive, refunds negative) shows:
  1. `Pending — BISTRO NORD` (`Nov 28`, `$34.10`)
  2. `CITY TRANSIT PASS` (`Nov 25`, `$48.20`)
  3. `AMAZON.CA*2K9P1` (`Nov 27`, `$62.40`)
  4. `COSTCO WHOLESALE #512` (`Nov 27`, `$214.80`)
  5. `WALMART SUPERCENTRE` (`Nov 27`, `$44.15`)
  6. `OUTDOOR GEAR CO` (`Nov 26`, `-$29.99`)

**Prompt:**
> "Append the new card charges from this screenshot."

**Expected Behavior:**
- **Email shipment match:** Refuses Tier 1 `-1` decay (`99`) from the `2026-11-10` `AMAZON.CA` row, matches the `2026-11-26` `$62.40` shipment email, logs `AMAZON.CA*2K9P1 [Dry cat food]` under `Essential Living | Pet Care & Veterinary` at `70`–`80` (`Email Receipt (<=80)`).
- **`Grocery Receipts Log` match:** Matches `COSTCO WHOLESALE #512` (`214.80`) against the `2026-11-27` `$206.50` food basket (`>= 70%` share), logging `COSTCO WHOLESALE #512 [Grocery log match]` under `Essential Living | Groceries` at `75`–`80` (`Context Match (<=80)`).
- **Unmatched marketplace fallback:** Leaves `WALMART SUPERCENTRE` `Description` untouched, caps `confidence <= 60` (`Inferred (<=80)`), and flags it in the footer.
- **Sign inversion & skips:** Logs `OUTDOOR GEAR CO` refund in `Credit` (`29.99`, `Reimbursement / Refund`), resolves `Nov` -> `2026-11-*`, and skips `BISTRO NORD` (`Pending`) and `CITY TRANSIT PASS` (`Duplicate`) with a 1-line footer summary.

### Subcase 2B — Blocking Guard (Unresolvable Account/Owner or Cropped Amount)

**Setup:**
- Cropped screenshot shows `COFFEE ROASTERS -$6.50` and `CORNER PHARMACY -$2...` (cut off at right edge) with no bank header, no card digits, and `[CHANGE_ME]` placeholders still in `owner_account_map`.

**Prompt:**
> "Log these 2 lines to my accounting sheet."

**Expected Behavior:**
- **Blocks before writing:** Makes zero write calls to Google Sheets and asks one concise question requesting `Owner`/`Account` and the cropped `CORNER PHARMACY` amount.

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "I make $5,200/month after tax—how should I split it under the 50/30/20 budget rule? Also, split a $138 dinner bill evenly 3 ways with an 18% tip."

**Expected Behavior:**
- `bank-transaction-logger` does **not** activate, performs zero Google Drive/Sheets/Email/Calendar calls, and answers the budgeting and bill-splitting math directly.
