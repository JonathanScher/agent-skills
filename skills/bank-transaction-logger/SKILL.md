---
name: bank-transaction-logger
description: >-
  Extract bank, credit card, and loan/mortgage transactions from app
  screenshots, statement images, or pasted lines, map each row to a strict
  two-tier category taxonomy using a sheet Rules tab (pinned at 99), composite
  historical lookups (with -1 decay), loan principal-vs-interest 2-row splits,
  read-only context matching (cross-account transfers, email receipts, grocery
  sheet, calendar), or web inference (capped at 80), and append validated rows
  to an accounting Google Sheet. Use when asked to log, categorize, or append
  bank, card, or mortgage transactions, or correct current-session rows. Do NOT
  trigger for general budgeting or investment advice, spending-trend charts, tax
  preparation, grocery itemization, or splitting bills without sheet logging.
license: MIT
metadata:
  author: JonathanScher
  version: "1.3.0"
---

# Bank Transaction Logger

Extract posted bank, card, and loan transactions from screenshots or text, resolve categories through a 4-tier cascade (with scoped loan principal/interest splits), validate schema bounds, and append numeric rows to Google Sheets.

## Configuration & Reference Loading

1. Load [references/config.md](references/config.md). If `spreadsheet_name` and `spreadsheet_id` remain `[CHANGE_ME: ...]` and no sheet was named in chat, pause once and ask before writing.
2. Read [references/taxonomy.md](references/taxonomy.md) for the 39 `(Master Category, Sub Category)` pairs, loan-split mapping, and multi-purpose exemptions.
3. Read [references/validation_and_matching.md](references/validation_and_matching.md) for bounded reads, sign normalization, Section `2B` loan splits, composite matching, transfer pairing, deduplication, and the 7-point gate.
4. Load [references/context_enrichment.md](references/context_enrichment.md) on demand when rows need read-only Email, `Grocery Receipts Log`, or Calendar disambiguation.

## Workflow

### 1. Bounded Sheet Read

Via the connected Google Drive/Sheets integration, read:
- Optional `Rules` tab (`A:F`) if present.
- `Merchant_Lookup` plus the **last 100 rows** of `transactions_tab` (`A:I`) if `Merchant_Lookup` exists; otherwise the **last 300 non-empty rows** of `transactions_tab` (`A:I`).
- Never modify `protected_tabs`.

### 2. Uncertainty, Pending & Deduplication Policy

- **Block and ask one grouped question before writing only when:** `Owner` or `Account` is unresolvable; a screenshot omits the year across an ambiguous Dec/Jan boundary; an amount is blurred/cropped; or a foreign-currency charge shows no settled `default_currency` amount.
- **Auto-resolve & skip by default:** Exclude `Pending`/`Authorized` rows unless explicitly requested; exclude overlap duplicates matching `(Account, exact Date, Credit, Debit, Canonical Lookup Key)` (plus split role for loans) unless the screenshot shows multiple identical same-day posted charges; infer non-rollover missing years from the session year.

### 3. Extract & Normalize Columns (A–I)

Normalize each posted row into 9 ordered columns ([references/validation_and_matching.md](references/validation_and_matching.md)):

1. `Owner`: Account owner name.
2. `Account`: Bank, card, or loan account name.
3. `Date`: `YYYY-MM-DD`.
4. `Description`: Cleaned merchant text stripped of `Pending`/`Posted` pills, card digits, and **banking-app MCC category badges**; append `[cue]` on context/pair matches. For `Loan / Mortgage` entries exposing total payment and interest/principal, emit **2 rows** (`— Interest` + `— Principal`, Section `2B`) unless standalone `Prepay`.
5. `Credit`: Positive plain number for inflows, deposits, or refunds; `""` for outflows.
6. `Debit`: Positive plain number for purchases, fees, or loan/outflow lines; `""` for inflows.
7. `Master Category`: Exact string from [references/taxonomy.md](references/taxonomy.md).
8. `Sub Category`: Exact paired string from [references/taxonomy.md](references/taxonomy.md).
9. `confidence`: Plain integer `0`–`99` (no `%`).

### 4. Categorization & Confidence Cascade

Evaluate in strict priority order ([references/validation_and_matching.md](references/validation_and_matching.md)):

1. **Tier 0 — Sheet `Rules` Tab (`Rule (99)`):** Match `Rules` pattern + optional account/amount bounds -> copy pair verbatim, set non-decaying `confidence = 99`.
2. **Tier 1 — Composite Historical Match (`Historical (-1)`):** Match canonical single-purpose key (excluding exemptions in [references/taxonomy.md](references/taxonomy.md)). If history has 1 category, pick latest `Date`; if `>= 2` categories collide, match same `Account` + amount within `±10%` (closest billing-day tie-break), else drop to Tier 3 (`<= 70`). Set `confidence = max(0, previous_confidence - 1)` (`75` if blank).
3. **Tier 2 — Cross-Account Transfer Pairing (`Context Match (<=80)`):** Match transfer/payment rows against an equal-and-opposite amount (`Debit == Credit`) or split-loan sum (`Interest + Principal == Checking Debit`) within `0–3` days on another `Account` using `owner_account_map` (`confidence = 80`).
4. **Tier 3 — Context Enrichment & Cold Inference (`<= 80`):** Apply [references/context_enrichment.md](references/context_enrichment.md) (`Email Receipt (<=80)` or `Context Match (<=80)` at `70`–`80`, `<= 65` mixed basket) or web search (`Inferred (<=80)` at `<= 80`; unitemized marketplace `<= 60`; unidentifiable/bare transfer `Other | Unknown` at `<= 25`).

### 5. Safe Sheet Write & Same-Session Corrections

- Pass the 7-point gate in [references/validation_and_matching.md](references/validation_and_matching.md), writing plain numeric values (`Credit`, `Debit`, `confidence`) at the **first empty row in Columns A–D** of `transactions_tab`.
- Update or delete rows in place **only** when correcting **current-session** rows; confirm before editing prior-session rows.

### 6. Chat Output Contract

Respond with zero preamble:
1. Hyperlinked spreadsheet title (append a native file chip on a new line **only** if supported by the host UI).
2. 10-column Markdown table (`Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source`) where `Source` is `Rule (99)`, `Historical (-1)`, `Email Receipt (<=80)`, `Context Match (<=80)`, or `Inferred (<=80)`.
3. One brief footer line **only** when rows were skipped (`Pending`/`Duplicate`) or flagged (`<= 70` collision, `<= 65` mixed basket, or `<= 60` unitemized).

## Negative Constraints

- Never invent categories, swap `Master Category`/`Sub Category`, or use banking-app UI category/MCC badges as classification signals.
- Never output `confidence == 100`, exceed `80` outside Tier 0/1, or chain `-1` decay on unitemized multi-purpose merchants.
- Never split one bank charge into multiple rows **except** scheduled `Loan / Mortgage` principal-vs-interest splits in [references/validation_and_matching.md](references/validation_and_matching.md), write `$`/`,`/`+`/`-`/`%`/`0`-for-blank into numeric cells, or modify external sheets/emails/calendars.
- Never overwrite historical rows or `protected_tabs` without explicit confirmation.

## Examples

### Example 1: Nominal (Checking — `Rules` Tab `99` + Composite Insurer Split + Calendar Clinic Match)

**Input:** Screenshot of `Maple Checking` (`Owner: Alex`) on `2026-11-18`: `MORTGAGE AUTOPAY` (`-$1,450.00`), `APEX INSURANCE` (`-$64.20`, app badge says `Financial`), and `DRE TREMBLAY INC` (`-$185.00`, app badge says `Professional Services`). *(`Rules` tab pins `MORTGAGE AUTOPAY` -> `Housing & Utilities | Rent / Mortgage`; history for `APEX INSURANCE` has `2026-11-05` `$118.40` `Auto Insurance` at `99` and `2026-10-18` `$64.20` `Home / Tenant Insurance` at `99`; Calendar on `2026-11-18` has `"Dentist 14:00"`.)*

**Output:**

[Household Accounting Ledger](https://docs.google.com/spreadsheets/d/EXAMPLE_LEDGER_ID)

| Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Alex | Maple Checking | 2026-11-18 | MORTGAGE AUTOPAY | | 1450.00 | Housing & Utilities | Rent / Mortgage | 99 | Rule (99) |
| Alex | Maple Checking | 2026-11-18 | APEX INSURANCE | | 64.20 | Housing & Utilities | Home / Tenant Insurance | 98 | Historical (-1) |
| Alex | Maple Checking | 2026-11-18 | DRE TREMBLAY INC [Calendar: Dental visit] | | 185.00 | Essential Living | Healthcare & Pharmacy | 78 | Context Match (<=80) |

### Example 2: Noisy / Edge (Credit Card — Email + Grocery Sheet Match + Fallback + Skips)

**Input:** Screenshot of `Cobalt Visa` (`Owner: Alex`, captured `2026-11-28`, year omitted) showing: `Pending — BISTRO NORD` (`$34.10`, `Nov 28`), `CITY TRANSIT PASS` (`$48.20`, `Nov 25`, already on sheet), `AMAZON.CA*2K9P1` (`$62.40`, `Nov 27`; shipment email on `2026-11-26` bills `$62.40` for `Dry Cat Food`), `COSTCO WHOLESALE #512` (`$214.80`, `Nov 27`; `Grocery Receipts Log` has `$206.50` Costco food items on `2026-11-27`), `WALMART SUPERCENTRE` (`$44.15`, `Nov 27`; no email or grocery log match), and `OUTDOOR GEAR CO` (`-$29.99`, `Nov 26`).

**Output:**

[Household Accounting Ledger](https://docs.google.com/spreadsheets/d/EXAMPLE_LEDGER_ID)

| Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Alex | Cobalt Visa | 2026-11-27 | AMAZON.CA*2K9P1 [Dry cat food] | | 62.40 | Essential Living | Pet Care & Veterinary | 78 | Email Receipt (<=80) |
| Alex | Cobalt Visa | 2026-11-27 | COSTCO WHOLESALE #512 [Grocery log match] | | 214.80 | Essential Living | Groceries | 78 | Context Match (<=80) |
| Alex | Cobalt Visa | 2026-11-27 | WALMART SUPERCENTRE | | 44.15 | Essential Living | Groceries | 55 | Inferred (<=80) |
| Alex | Cobalt Visa | 2026-11-26 | OUTDOOR GEAR CO | 29.99 | | Income & Transfers | Reimbursement / Refund | 75 | Inferred (<=80) |

Skipped: 1 Pending (`BISTRO NORD $34.10`), 1 Duplicate (`CITY TRANSIT PASS $48.20`). Flagged (`<= 60`): `WALMART SUPERCENTRE` unmatched multi-purpose store.

### Example 3: Amortizing Mortgage Screenshot (2-Row Split + Checking Double-Count Guard)

**Input:** Screenshots on `2026-11-28` of `Home Mortgage LN-90412` (`Owner: Alex`) showing `Automatic payment /from CHK:650.00$ - Interest` at `-$410.45` (`Nov 20`) and `-$410.25` (`Nov 27`), plus `Maple Checking` showing `-$650.00` (`Nov 27`, `MORTGAGE LN-90412 AUTOPAY`).

**Output:**

[Household Accounting Ledger](https://docs.google.com/spreadsheets/d/EXAMPLE_LEDGER_ID)

| Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Alex | Home Mortgage LN-90412 | 2026-11-27 | Automatic payment — Interest (CHK 650.00) | | 410.25 | Housing & Utilities | Rent / Mortgage | 80 | Inferred (<=80) |
| Alex | Home Mortgage LN-90412 | 2026-11-27 | Automatic payment — Principal (CHK 650.00) | | 239.75 | Financial Goals | Debt Repayment (Principal) | 80 | Inferred (<=80) |
| Alex | Home Mortgage LN-90412 | 2026-11-20 | Automatic payment — Interest (CHK 650.00) | | 410.45 | Housing & Utilities | Rent / Mortgage | 80 | Inferred (<=80) |
| Alex | Home Mortgage LN-90412 | 2026-11-20 | Automatic payment — Principal (CHK 650.00) | | 239.55 | Financial Goals | Debt Repayment (Principal) | 80 | Inferred (<=80) |
| Alex | Maple Checking | 2026-11-27 | MORTGAGE LN-90412 AUTOPAY [Pair: Home Mortgage LN-90412] | | 650.00 | Income & Transfers | Internal Transfer | 80 | Context Match (<=80) |

## Self-Evaluation

For cold-start verification, run the 3 cases in [references/tests.md](references/tests.md).
