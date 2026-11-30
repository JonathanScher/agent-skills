# Pure-Markdown Validation, Matching & Deduplication Rules

Because `bank-transaction-logger` runs in Markdown-only environments without Python scripts, apply these deterministic rules before writing any rows to Google Sheets.

## 1. Bounded Read Window & Optional Native Lookup Tab

- **Default bounded read:** Read only the **last 300 non-empty rows** of `transactions_tab` (`A:I`). Never scan multi-year full logs unless searching for a specific year-old recurring merchant fails and the sheet is small.
- **Optional native `=QUERY()` helper tab (`Merchant_Lookup`):** Users with large ledgers can create a read-only tab named `Merchant_Lookup` and paste in cell `A1`:
  ```text
  =QUERY(Transactions!A1:I, "SELECT D, MAX(C), G, H, MAX(I) WHERE A IS NOT NULL GROUP BY D, G, H ORDER BY MAX(C) DESC", 1)
  ```
- When `Merchant_Lookup` exists in the workbook, read `Merchant_Lookup` for full-history merchant matching plus only the **last 100 rows** of `transactions_tab` for overlap deduplication and `Owner`/`Account` conventions. Never modify `Merchant_Lookup` or any tab in `protected_tabs` in [config.md](config.md).

## 2. Sign Normalization Matrix

Verify the account's UI convention in [config.md](config.md) and visible labels so outflows always populate `Debit` and inflows always populate `Credit` as positive numbers:

| Account UI Convention | Outflow / Spend / Fee | Inflow / Refund / Payment Received |
| :--- | :--- | :--- |
| **Checking / Savings** (signed amounts) | Shown as `-142.65` or `DR` -> `Debit: 142.65`, `Credit: ""` | Shown as `+1250.00` or `CR` -> `Credit: 1250.00`, `Debit: ""` |
| **Standard Credit Card** (positive spend) | Shown as `84.32` -> `Debit: 84.32`, `Credit: ""` | Shown as `-29.99` or `CR` -> `Credit: 29.99`, `Debit: ""` |
| **Signed-Outflow Credit Card** (unified app) | Shown as `-84.32` -> cross-check [config.md](config.md) & merchant semantics -> `Debit: 84.32`, `Credit: ""` | Shown as `+500.00` (`PAYMENT - THANK YOU` / refund) -> `Credit: 500.00`, `Debit: ""` |

## 3. Description Cleaning & Canonical Merchant Key

1. **Stored `Description` (Column D):** Keep the human-readable merchant string, stripping banking UI chrome (`Pending`, `Posted`, card-last-4 pills, app category icons, and secondary FX rate sublines when the settled `default_currency` amount is shown). Collapse repeated whitespace. For multi-purpose or generic descriptors resolved via [email_receipt_lookup.md](email_receipt_lookup.md), append a concise 2–5 word `[item cue]` suffix (e.g., `AMAZON.CA*2K9P1 [Dry cat food]`).
2. **Canonical Lookup Key (Case A matching only):**
   - Uppercase and strip accents.
   - Strip payment processor prefixes (`SQ *`, `TST*`, `SP *`, `PP*`, `PAYPAL *`, `STRIPE*`).
   - Strip store/branch numbers (`#412`, `STORE 18`) and trailing POS date/auth codes.
   - Preserve single-purpose sub-brand qualifiers (`COSTCO GAS` != `COSTCO WHOLESALE`; `UBER EATS` != `UBER TRIP`).

## 4. Exact Confidence Scoring Rules

`100` is reserved strictly for human-verified sheet entries; never output `100` from the skill.

- **Case A — Single-purpose historical match (latest `Date` wins):**
  - Match the canonical lookup key against prior rows (excluding multi-purpose merchants and generic rails listed in [taxonomy.md](taxonomy.md)).
  - Pick the row with the **most recent `Date`**. If multiple matches share that date, prefer the higher prior `confidence`.
  - Copy `Master Category` and `Sub Category` verbatim.
  - Compute `confidence = max(0, previous_confidence - 1)` when `previous_confidence` is an integer `0..100`. If prior `confidence` is blank or non-numeric, set `confidence = 75`.
- **Case B — Cold inference, web search, or email receipt lookup (hard cap `80`):**
  - `70`–`80`: Multi-purpose merchant or generic rail matched to a single-category or `>= 70%` dominant-category receipt via [email_receipt_lookup.md](email_receipt_lookup.md) (`Email Receipt (<=80)`).
  - `65`–`80`: Clear single-purpose merchant verified by domain knowledge or web search (`Inferred (<=80)`).
  - `<= 65`: Mixed-category email receipt (`< 70%` dominant share; flag in footer) or partial-clue cold store match (`45`–`65`).
  - `<= 60`: Unitemized multi-purpose marketplace/superstore (`AMAZON`, `COSTCO WHOLESALE`, `WALMART`, etc.) without an email match.
  - `<= 25`: Unidentifiable cryptic merchant after web search, or bare transfer/ATM withdrawal with no email or counterparty clue (`Other | Unknown`).

## 5. Overlap Deduplication Rule

Before appending, compare each posted candidate row against existing `transactions_tab` rows:

- Match on `(Account, exact Date, Credit, Debit, Canonical Merchant Key)`.
- Skip the candidate as `Duplicate` when an identical row already exists in the sheet.
- **Same-day twin purchase exception:** If the uploaded screenshot itself shows `N` distinct posted charges matching `(Account, Date, Credit, Debit, Canonical Merchant Key)` (e.g., two separate coffee purchases on the same day), preserve up to `N` total rows for that date rather than dropping the second charge.

## 6. Pre-Write 7-Point Gate & First-Empty-Row Targeting

Verify every candidate row against all 7 checks before calling the Google Sheets write tool:

1. **Exact 9 columns (`A:I`):** `Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence`.
2. **Valid ISO date:** `Date` matches `YYYY-MM-DD` (valid calendar day).
3. **`Credit` XOR `Debit`:** Exactly one is a positive plain number (`> 0`, at most 2 decimals, no `$`, commas, or `+`/`-` signs); the unused column is empty `""` (never `0` or `" "`).
4. **Taxonomy membership:** `(Master Category, Sub Category)` matches an exact row in [taxonomy.md](taxonomy.md).
5. **Valid integer confidence:** Plain integer `0..100` with no `%` symbol, respecting Case B (`<= 80`), multi-purpose (`<= 60`), and `Other | Unknown` (`<= 25`) caps.
6. **Clean batch:** Zero `Pending`/`Authorized` rows (unless explicitly requested) and zero overlap `Duplicate` rows included.
7. **First-empty-row write target:** Inspect Columns `A:D` of `transactions_tab` to locate the **first empty row** below existing data and write into that range (so pre-formatted empty table rows like `A1:I1000` never push appends to row `1001`). Do not alter cell formatting unless asked.
