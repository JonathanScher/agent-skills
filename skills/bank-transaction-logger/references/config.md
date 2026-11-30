# User Configuration (Dummy Placeholders — Customize Before Use)

Replace every `[CHANGE_ME: ...]` value below with your personal settings before activating `bank-transaction-logger`. Keep personal spreadsheet IDs, account names, and private rules in this file rather than in `SKILL.md`. See [validation_and_matching.md](validation_and_matching.md) and [context_enrichment.md](context_enrichment.md) for matching rules.

## 1. Google Sheet Target

- `spreadsheet_name`: `[CHANGE_ME: Household Accounting Ledger]`
- `spreadsheet_id`: `[CHANGE_ME: OPTIONAL_GOOGLE_SHEET_ID]` *(Leave as placeholder to search Google Drive by `spreadsheet_name`, or set the exact file ID to skip search.)*
- `transactions_tab`: `[CHANGE_ME: Transactions]`
- `rules_tab`: `Rules` *(Optional read-only user rules tab `Merchant Pattern | Account | Min Amount | Max Amount | Master Category | Sub Category` pinned at `confidence: 99`; see [validation_and_matching.md](validation_and_matching.md).)*
- `merchant_lookup_tab`: `Merchant_Lookup` *(Optional read-only native `=QUERY()` helper tab; see [validation_and_matching.md](validation_and_matching.md).)*
- `protected_tabs`: `Rules`, `Merchant_Lookup`, `Dashboard`, `Budget`, `Net Worth`, `[CHANGE_ME: Other Formula Tabs]` *(Tabs this skill must never modify or overwrite.)*
- `recent_history_rows`: `300` *(Tail rows read from `transactions_tab` when `Merchant_Lookup` is absent.)*

## 2. Locale & Ingestion Policy Defaults

- `timezone`: `[CHANGE_ME: America/New_York]` *(IANA timezone used to resolve undated relative dates or missing-year checks.)*
- `default_currency`: `[CHANGE_ME: USD]` *(Primary ledger currency.)*
- `home_city_or_region`: `[CHANGE_ME: Boston, MA]` *(Used with calendar trip windows to distinguish local spend from travel.)*
- `pending_policy`: `skip` *(`skip` = exclude `Pending`/`Authorized` unposted rows by default and report count; override only when explicitly requested in chat.)*

## 3. Account Mapping, Sign Conventions & Transfer Roles (`owner_account_map`)

Map banking app cues or card last-4 digits to your exact ledger `Owner`, `Account`, UI sign convention, and cross-account transfer destination category:

| Screenshot Cue / Last 4 | Owner | Account | Account Type | UI Sign Convention | Inbound Transfer Category |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `[CHANGE_ME: Checking *1234]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: Main Checking]` | `Checking` | `Negative (-) -> Debit; Positive (+) -> Credit` | `Income & Transfers \| Internal Transfer` |
| `[CHANGE_ME: Rewards Visa *5678]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: Rewards Visa]` | `Credit Card` | `Positive (+) -> Debit; Negative (-) -> Credit` | `Income & Transfers \| Internal Transfer` |
| `[CHANGE_ME: Joint Card *9012]` | `[CHANGE_ME: Joint]` | `[CHANGE_ME: Joint Mastercard]` | `Credit Card` | `Positive (+) -> Debit; Negative (-) -> Credit` | `Income & Transfers \| Internal Transfer` |
| `[CHANGE_ME: High-Interest Savings *3456]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: High-Yield Savings]` | `Savings` | `Negative (-) -> Debit; Positive (+) -> Credit` | `Financial Goals \| High-Yield Savings` |
| `[CHANGE_ME: Tax-Free / Roth *7890]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: Tax-Advantaged Account]` | `Investment` | `Negative (-) -> Debit; Positive (+) -> Credit` | `Financial Goals \| Tax-Advantaged Accounts` |
| `[CHANGE_ME: Mortgage *LN1]` | `[CHANGE_ME: Joint]` | `[CHANGE_ME: Home Mortgage]` | `Loan / Mortgage` | `Split: Interest -> Housing & Utilities \| Rent / Mortgage; Principal -> Financial Goals \| Debt Repayment (Principal)` | `Income & Transfers \| Internal Transfer (on funding Checking)` |

## 4. Optional Read-Only Context Connectors

Used by [context_enrichment.md](context_enrichment.md) when the corresponding connector is available in the host environment:

### 4A. Email Receipt Lookup (Multi-Purpose & Generic Descriptors Only)

- `email_lookup_enabled`: `true`
- `email_lookback_days_before`: `14`
- `email_lookahead_days_after`: `2`
- `email_sender_queries`:
  - `AMAZON` / `AMZN`: `from:(amazon.com OR amazon.ca OR auto-confirm OR shipment-tracking)`
  - `APPLE.COM/BILL`: `from:(apple.com OR email.apple.com)`
  - `GOOGLE *SERVICES`: `from:(google.com OR payments-noreply@google.com)`
  - `PAYPAL`: `from:(paypal.com OR service@paypal)`
  - `INTERAC E-TRANSFER` / `ZELLE` / `VENMO`: `from:(interac.ca OR zellepay.com OR venmo.com OR [CHANGE_ME: OPTIONAL_BANK_ALERT_SENDER])`
  - `COSTCO` / `WALMART` / `TARGET`: `from:(costco OR walmart OR target)`

### 4B. Grocery Receipts Sheet Cross-Check (In-Store Superstores)

- `grocery_receipts_sheet_name`: `[CHANGE_ME: OPTIONAL_Grocery Receipts Log]` *(Set to `None` if unused.)*
- `grocery_receipts_sheet_id`: `[CHANGE_ME: OPTIONAL_GROCERY_SHEET_ID]`
- `grocery_receipts_tab`: `[CHANGE_ME: Receipts]`
- `grocery_receipts_columns`: `Date | Shop | Description | Details | Amount | Price | Price per kg | unit | Category`

### 4C. Google Calendar Context (Trips & Same-Day Appointments)

- `calendar_lookup_enabled`: `true` *(Queries `Date - 1d` to `Date + 1d` only for cryptic descriptors or out-of-region spend; skipped automatically if no calendar tool is connected.)*
