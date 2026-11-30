---
name: bank-transaction-logger
description: >-
  Extract bank and credit card transactions from banking app screenshots,
  statement images, or pasted transaction lines, map each row to a strict
  two-tier category taxonomy using historical spreadsheet lookups (with -1
  confidence decay), scoped read-only email receipt matching for generic
  merchants, or web-assisted inference (capped at 80), and append validated
  rows to an accounting Google Sheet. Use when asked to log, categorize, or
  append bank or card transactions into an accounting or budget spreadsheet, or
  to correct rows logged earlier in the current session. Do NOT trigger for
  general budgeting or investment advice, historical spending-trend analysis or
  charts, tax preparation, grocery receipt itemization, or splitting restaurant
  bills without logging to the accounting sheet.
license: MIT
metadata:
  author: JonathanScher
  version: "1.1.0"
---

# Bank Transaction Logger

Extract bank and credit card transactions from screenshots or pasted lines, categorize via bounded history decay, scoped email receipt lookup, or web-assisted inference, validate schema bounds, and append numeric rows to Google Sheets.

## Configuration & Reference Loading

1. Load [references/config.md](references/config.md). If `spreadsheet_name` and `spreadsheet_id` remain `[CHANGE_ME: ...]` placeholders and the user named no spreadsheet in chat, pause once and ask for the target sheet before writing.
2. Read [references/taxonomy.md](references/taxonomy.md) for the exact 39 `(Master Category, Sub Category)` pairs, disambiguation rules, and multi-purpose merchant exemptions.
3. Read [references/validation_and_matching.md](references/validation_and_matching.md) for bounded reads, UI sign normalization, canonical keys, deduplication, and the pre-write gate.
4. Load [references/email_receipt_lookup.md](references/email_receipt_lookup.md) on demand only when a batch contains exempt multi-purpose merchants or generic payment rails.

## Workflow

### 1. Bounded Sheet Read

Locate the configured workbook via the connected Google Drive/Sheets integration:
- If `Merchant_Lookup` exists, read `Merchant_Lookup` plus the **last 100 rows** of `transactions_tab` (`A:I`).
- Otherwise read the **last 300 non-empty rows** of `transactions_tab` (`A:I`).
- Never modify `Merchant_Lookup` or any tab in `protected_tabs`.

### 2. Uncertainty, Pending & Deduplication Policy

- **Block and ask one grouped question before writing only when:** `Owner` or `Account` cannot be resolved from the prompt, screenshot, `owner_account_map`, or existing sheet rows; a screenshot omits the year across an ambiguous Dec/Jan boundary; an amount is blurred or cropped; or a foreign-currency charge shows no settled `default_currency` amount.
- **Auto-resolve & skip by default:**
  - Exclude `Pending`/`Authorized` rows unless the user explicitly asks to log pending entries.
  - Exclude overlap duplicates matching `(Account, exact Date, Credit, Debit, Canonical Merchant Key)` unless the screenshot itself shows multiple identical same-day posted charges.
  - Infer missing non-rollover screenshot years from the current session year.

### 3. Extract & Normalize Columns (A–I)

Normalize every posted transaction into 9 ordered columns using the sign matrix in [references/validation_and_matching.md](references/validation_and_matching.md):

1. `Owner`: Account owner name.
2. `Account`: Bank or card account name.
3. `Date`: `YYYY-MM-DD`.
4. `Description`: Cleaned merchant text without `Pending`/`Posted` badges, card digits, or icons; append a concise `[item cue]` when resolved via [references/email_receipt_lookup.md](references/email_receipt_lookup.md).
5. `Credit`: Positive plain number for inflows, deposits, or refunds; `""` for outflows.
6. `Debit`: Positive plain number for purchases, fees, or outflows; `""` for inflows.
7. `Master Category`: Exact string from [references/taxonomy.md](references/taxonomy.md).
8. `Sub Category`: Exact paired string from [references/taxonomy.md](references/taxonomy.md).
9. `confidence`: Plain integer `0`–`100` (no `%`).

### 4. Categorization & Confidence Decay

- **Case A — Historical Single-Purpose Match:** Compute the canonical merchant key (excluding multi-purpose merchants and generic rails in [references/taxonomy.md](references/taxonomy.md)), select the **most recent** matching row by `Date`, copy `(Master Category, Sub Category)` verbatim, and set `confidence = max(0, previous_confidence - 1)` (`75` if blank/non-numeric).
- **Case B — Email Receipt & Cold Inference (`confidence <= 80`):**
  - *Multi-purpose / generic rail:* If an email connector is available, follow [references/email_receipt_lookup.md](references/email_receipt_lookup.md) (`[-14d, +2d]`, exact amount `±0.05`, shipment-first) and score `70`–`80` (`<= 65` if `< 70%` mixed box) as `Email Receipt (<=80)`. If unavailable, redacted, or unmatched, score `<= 60` (`Other | Unknown` at `<= 25` for bare transfers) as `Inferred (<=80)`.
  - *Single-purpose cold merchant:* Use domain knowledge and web search on cryptic descriptors; score `<= 80` (`Other | Unknown` at `<= 25` if unidentifiable) as `Inferred (<=80)`.

### 5. Safe Sheet Write & Same-Session Corrections

- Pass the 7-point gate in [references/validation_and_matching.md](references/validation_and_matching.md).
- Write plain numeric values (`Credit`, `Debit`, `confidence`) starting at the **first empty row in Columns A–D** of `transactions_tab` without altering styling.
- Update or delete existing rows in place **only** when correcting rows logged earlier in the **current session**; require explicit confirmation before editing prior-session rows.

### 6. Chat Output Contract

Respond with zero preamble:
1. Hyperlinked spreadsheet title (append a native file chip on a new line **only** if supported by the host UI).
2. 10-column Markdown table (`Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source`) where `Source` is `Historical (-1)`, `Email Receipt (<=80)`, or `Inferred (<=80)`.
3. One brief footer line **only** when rows were skipped (`Pending`/`Duplicate`), mixed-box (`<= 65`), or flagged (`confidence <= 60`).

## Negative Constraints

- Never invent categories, translate taxonomy labels, or swap `Master Category` and `Sub Category`.
- Never assign `confidence > 80` on cold or email-assisted inference, or chain `-1` historical decay on unitemized multi-purpose merchants.
- Never split one bank charge into multiple rows, write `$`/`,`/`+`/`-`/`%`/`0`-for-blank into numeric cells, or draft/send/modify emails.
- Never overwrite historical rows or touch `protected_tabs` without explicit user confirmation.

## Examples

### Example 1: Nominal (Checking Screenshot — Historical Decay + Web-Inferred Vet Clinic)

**Input:** Screenshot of `Maple Checking` (`Owner: Alex`) showing posted transactions on `2026-11-14`: `METRO MARKET #412` (`-$142.65`) and `RIVERSIDE VET CLINIC` (`-$95.00`). *(Sheet history: `2026-11-02` `METRO MARKET #412` -> `Essential Living | Groceries`, `confidence: 99`; no prior `RIVERSIDE VET CLINIC` rows.)*

**Output:**

[Household Accounting Ledger](https://docs.google.com/spreadsheets/d/EXAMPLE_LEDGER_ID)

| Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Alex | Maple Checking | 2026-11-14 | METRO MARKET #412 | | 142.65 | Essential Living | Groceries | 98 | Historical (-1) |
| Alex | Maple Checking | 2026-11-14 | RIVERSIDE VET CLINIC | | 95.00 | Essential Living | Pet Care & Veterinary | 75 | Inferred (<=80) |

### Example 2: Noisy / Edge (Credit Card — Email Match + Unmatched Fallback + Skips)

**Input:** Screenshot of `Cobalt Visa` (`Owner: Alex`, captured `2026-11-28`, year omitted on rows) showing: `Pending — BISTRO NORD` (`$34.10`, `Nov 28`), `CITY TRANSIT PASS` (`$48.20`, `Nov 25`, already on sheet), `AMAZON.CA*2K9P1` (`$62.40`, `Nov 27`; prior `AMAZON.CA` row is `Electronics & Tech`, `confidence: 100`; shipment email on `2026-11-26` bills `$62.40` for `Dry Cat Food 7 kg`), `WALMART SUPERCENTRE` (`$44.15`, `Nov 27`; no matching email receipt), and `OUTDOOR GEAR CO` (`-$29.99`, `Nov 26`).

**Output:**

[Household Accounting Ledger](https://docs.google.com/spreadsheets/d/EXAMPLE_LEDGER_ID)

| Owner | Account | Date | Description | Credit | Debit | Master Category | Sub Category | confidence | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Alex | Cobalt Visa | 2026-11-27 | AMAZON.CA*2K9P1 [Dry cat food] | | 62.40 | Essential Living | Pet Care & Veterinary | 78 | Email Receipt (<=80) |
| Alex | Cobalt Visa | 2026-11-27 | WALMART SUPERCENTRE | | 44.15 | Essential Living | Groceries | 55 | Inferred (<=80) |
| Alex | Cobalt Visa | 2026-11-26 | OUTDOOR GEAR CO | 29.99 | | Income & Transfers | Reimbursement / Refund | 75 | Inferred (<=80) |

Skipped: 1 Pending (`BISTRO NORD $34.10`), 1 Duplicate (`CITY TRANSIT PASS $48.20`). Flagged (`<= 60`): `WALMART SUPERCENTRE` unmatched multi-purpose store.

## Self-Evaluation

For cold-start verification, run the 3 cases in [references/tests.md](references/tests.md).
