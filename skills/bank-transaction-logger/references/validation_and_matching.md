# Pure-Markdown Validation, Matching & Deduplication Rules

Because `bank-transaction-logger` runs in Markdown-only environments without Python scripts, apply these deterministic rules before writing any rows to Google Sheets.

## 1. Bounded Read Window, `Rules` Tab & `Merchant_Lookup` Tab

- **Optional user `Rules` tab (`rules_tab` in [config.md](config.md)):** If a `Rules` tab exists (`A:F`: `Merchant Pattern | Account | Min Amount | Max Amount | Master Category | Sub Category`), read all rows once. Blank `Account`, `Min Amount`, or `Max Amount` cells act as wildcards.
- **Optional native `=QUERY()` helper tab (`Merchant_Lookup`):** Users with large ledgers can create a read-only tab named `Merchant_Lookup` and paste in cell `A1` (grouping by merchant, account, and category while keeping recent amount/date anchors):
  ```text
  =QUERY(Transactions!A1:I, "SELECT D, B, MAX(C), AVG(E), AVG(F), G, H, MAX(I) WHERE A IS NOT NULL GROUP BY D, B, G, H ORDER BY MAX(C) DESC", 1)
  ```
- **Bounded `transactions_tab` read:** When `Merchant_Lookup` exists, read `Merchant_Lookup` plus the **last 100 rows** of `transactions_tab` (`A:I`). Otherwise read the **last 300 non-empty rows** of `transactions_tab` (`A:I`). Never modify `Rules`, `Merchant_Lookup`, or any tab in `protected_tabs`.

## 2. Sign Normalization Matrix

Verify the account's UI convention in [config.md](config.md) and visible labels so outflows always populate `Debit` and inflows always populate `Credit` as positive numbers:

| Account UI Convention | Outflow / Spend / Fee | Inflow / Refund / Payment Received |
| :--- | :--- | :--- |
| **Checking / Savings** (signed amounts) | Shown as `-142.65` or `DR` -> `Debit: 142.65`, `Credit: ""` | Shown as `+1250.00` or `CR` -> `Credit: 1250.00`, `Debit: ""` |
| **Standard Credit Card** (positive spend) | Shown as `84.32` -> `Debit: 84.32`, `Credit: ""` | Shown as `-29.99` or `CR` -> `Credit: 29.99`, `Debit: ""` |
| **Signed-Outflow Credit Card** (unified app) | Shown as `-84.32` -> cross-check [config.md](config.md) & merchant semantics -> `Debit: 84.32`, `Credit: ""` | Shown as `+500.00` (`PAYMENT - THANK YOU` / refund) -> `Credit: 500.00`, `Debit: ""` |

## 2B. Amortizing Loan & Mortgage Split Rule (Scoped 2-Row Exception)

1. **Sole exception to `1 charge = 1 row`:** Trigger **only** on `Loan / Mortgage` accounts when an entry displays both `Total Payment` (e.g., `Automatic payment /from CHK:650.00$ - Interest`) and one component `X` (e.g., `-$410.25`). Never split retail, marketplace, or card charges.
2. **Exact cent math & multi-week amortization check:** Compute `Y = round(Total Payment - X, 2)` (`X > 0`, `Y > 0`, `X + Y == Total Payment` to `0.00`). Across `>= 2` consecutive regular equal payments (oldest `Date` -> newest `Date`), verify that the **decreasing** figure over time is assigned to **Interest** and the **increasing** remainder (`Total Payment - Interest`) is assigned to **Principal**.
3. **2-Row output format (plus standalone `Prepay`):**
   - Row 1 (Interest): `<Cleaned payment label> — Interest (<Funding cue> <Total Payment>)` | `Credit: ""` | `Debit: <Interest>` | `Housing & Utilities | Rent / Mortgage`
   - Row 2 (Principal): `<Cleaned payment label> — Principal (<Funding cue> <Total Payment>)` | `Credit: ""` | `Debit: <Principal>` | `Financial Goals | Debt Repayment (Principal)`
   - Standalone `Prepay` (principal-only lump sum with no interest component): **1 `Debit` row** -> `Financial Goals | Debt Repayment (Principal)`.

## 3. Description Cleaning, Anti-MCC Rule & Canonical Merchant Key

1. **Stored `Description` (Column D):** Keep the human-readable merchant string, stripping banking UI chrome (`Pending`, `Posted`, card-last-4 pills, app category icons, and secondary FX rate sublines when the settled `default_currency` amount is shown). Collapse repeated whitespace. When resolved via [context_enrichment.md](context_enrichment.md) or cross-account pairing, append a concise 2–5 word `[cue]` suffix (e.g., `AMAZON.CA*2K9P1 [Dry cat food]`).
2. **Ignore banking-app MCC badges:** Strip and **never** use banking UI auto-categories (`Shopping`, `Services`, `Health`, `Government`, etc.) as categorization hints—parent terminal MCCs (Square defaults, pharmacies, municipal camps) frequently misclassify purchases and anchor false guesses.
3. **Canonical Lookup Key:**
   - Uppercase and strip accents.
   - Strip payment processor prefixes (`SQ *`, `TST*`, `SP *`, `PP*`, `PAYPAL *`, `STRIPE*`).
   - Strip store/branch numbers (`#412`, `STORE 18`) and trailing POS date/auth codes.
   - Preserve single-purpose sub-brand qualifiers (`COSTCO GAS` != `COSTCO WHOLESALE`; `UBER EATS` != `UBER TRIP`).

## 4. Deterministic Categorization & Confidence Cascade

`100` is reserved strictly for human-verified rows edited directly in `transactions_tab`; never output `100` from the skill. Evaluate each row in strict priority order:

1. **Tier 0 — User `Rules` Tab Match (`Rule (99)`, Non-Decaying):**
   - Match `Canonical Lookup Key` (or raw `Description`) against `Merchant Pattern` in `Rules`, plus optional `Account` and `[Min Amount, Max Amount]` bounds. If multiple rules match, the most specific rule (with `Account` + amount bounds) wins.
   - Copy `(Master Category, Sub Category)` verbatim (must exist in [taxonomy.md](taxonomy.md)), set **`confidence = 99`** with zero `-1` decay, and report `Source: Rule (99)`.
2. **Tier 1 — Historical Single-Purpose Match with Composite Disambiguation (`Historical (-1)`):**
   - Exclude multi-purpose merchants and generic rails in [taxonomy.md](taxonomy.md).
   - **Single-category history:** If all prior matching rows share one unique `(Master Category, Sub Category)`, pick the **most recent `Date`** (highest `confidence` tie-break) and set `confidence = max(0, previous_confidence - 1)` (`75` if blank/non-numeric).
   - **Multi-category vendor collision (`>= 2` categories in history, e.g., same insurer billing Auto vs. Home insurance, or city property tax vs. water):** Filter prior rows on the same `Account` within **`±10%` of the transaction amount**, breaking ties by closest billing day-of-month (`±3` days) and then latest `Date`; apply `max(0, previous_confidence - 1)`. If **no** prior row falls within `±10%` of the amount, do **not** guess from date alone—fall through to Tier 3 capped at `<= 70` and flag in footer.
3. **Tier 2 — Cross-Account Transfer Pairing (`Context Match (<=80)` or `Historical (-1)`):**
   - For transfer, payment, or investment movement descriptors (`TRANSFER`, `VIREMENT`, `AUTOPAY`, `PAYMENT`), search recent `transactions_tab` rows and other screenshots in the current batch for an **equal and opposite amount** (`Debit == Credit`)—or the **exact sum** (`Debit_Interest + Debit_Principal == Debit_Checking`) of a split loan payment—on another `Account` within **`0`–`3` calendar days**:
     - Map using the destination/counterparty account's `Inbound Transfer Category` in [config.md](config.md) (`Internal Transfer` for checking/credit-card payoffs and funded loan splits; `High-Yield Savings`, `Tax-Advantaged Accounts`, or `Retirement Investments` for goal accounts), append `[Pair: <Other Account>]` if generic, and score **`confidence = 80`** (`Context Match (<=80)`), unless already matched at higher confidence via Tier 0/1.
4. **Tier 3 — External Read-Only Context & Cold Inference (Hard Cap `80`):**
   - `70`–`80`: Verified via [context_enrichment.md](context_enrichment.md) — single/dominant (`>= 70%`) Email Receipt (`Email Receipt (<=80)`), `Grocery Receipts Log` food-basket match (`Context Match (<=80)`), or Google Calendar trip/appointment match (`Context Match (<=80)`).
   - `65`–`80`: Clear single-purpose merchant verified by domain knowledge or web search (`Inferred (<=80)`).
   - `<= 65`: Mixed `< 70%` email/grocery basket or multi-category vendor amount anomaly (`<= 70`); flag in footer.
   - `<= 60`: Unitemized multi-purpose marketplace/superstore without email or grocery-sheet match (`Inferred (<=80)`).
   - `<= 25`: Unidentifiable cryptic merchant after calendar + web search, or bare transfer/ATM withdrawal with no pair/email clue (`Other | Unknown`, `Inferred (<=80)`).

## 5. Overlap Deduplication Rule

- Match candidate posted rows against existing `transactions_tab` rows on `(Account, exact Date, Credit, Debit, Canonical Lookup Key)` (ignoring any newly appended `[cue]` suffix). For loan splits, include the split role (`Interest` vs. `Principal`) so the two rows on the same date do not deduplicate each other, while re-uploaded screenshots still skip both as `Duplicate`.
- Skip as `Duplicate` when already present—except when the uploaded screenshot itself shows `N` distinct identical posted charges on that date (preserve up to `N` total rows).

## 6. Pre-Write 7-Point Gate & First-Empty-Row Targeting

1. **Exact 9 columns (`A:I`):** `Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence`.
2. **Valid ISO date:** `YYYY-MM-DD`.
3. **`Credit` XOR `Debit`:** One positive plain number (`> 0`, max 2 decimals, no `$`/`,`/signs); unused side is `""` (never `0` or `" "`).
4. **Taxonomy membership:** Exact verbatim pair in [taxonomy.md](taxonomy.md).
5. **Valid integer confidence:** `0..99` plain integer (no `%`), respecting Tier 0 (`99`), Tier 1 (`prev - 1`), and Tier 2/3 (`<= 80`, `<= 65`, `<= 60`, `<= 25`) caps.
6. **Clean batch:** Zero unrequested `Pending` rows and zero overlap `Duplicate` rows.
7. **First-empty-row target:** Write starting at the **first empty row in Columns `A:D`** of `transactions_tab` without altering cell formatting.
