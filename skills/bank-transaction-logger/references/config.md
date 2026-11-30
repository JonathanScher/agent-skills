# User Configuration (Dummy Placeholders — Customize Before Use)

Replace every `[CHANGE_ME: ...]` value below with your personal settings before activating `bank-transaction-logger`. Keep personal spreadsheet IDs, account names, and private rules in this file rather than in `SKILL.md`. See [validation_and_matching.md](validation_and_matching.md) for matching and schema rules.

## 1. Google Sheet Target

- `spreadsheet_name`: `[CHANGE_ME: Household Accounting Ledger]`
- `spreadsheet_id`: `[CHANGE_ME: OPTIONAL_GOOGLE_SHEET_ID]` *(Leave as placeholder to search Google Drive by `spreadsheet_name`, or set the exact file ID to skip search.)*
- `transactions_tab`: `[CHANGE_ME: Transactions]`
- `merchant_lookup_tab`: `Merchant_Lookup` *(Optional read-only native `=QUERY()` helper tab; see [validation_and_matching.md](validation_and_matching.md).)*
- `protected_tabs`: `Dashboard`, `Budget`, `Net Worth`, `[CHANGE_ME: Other Formula Tabs]` *(Tabs this skill must never modify or overwrite.)*
- `recent_history_rows`: `300` *(Tail rows read from `transactions_tab` when `Merchant_Lookup` is absent.)*

## 2. Locale & Ingestion Policy Defaults

- `timezone`: `[CHANGE_ME: America/New_York]` *(IANA timezone used to resolve undated relative dates or missing-year checks.)*
- `default_currency`: `[CHANGE_ME: USD]` *(Primary ledger currency.)*
- `pending_policy`: `skip` *(`skip` = exclude `Pending`/`Authorized` unposted rows by default and report count; override only when explicitly requested in chat.)*

## 3. Account Mapping & UI Sign Conventions (`owner_account_map`)

Map banking app cues or card last-4 digits to your exact ledger `Owner`, `Account`, and UI sign convention:

| Screenshot Cue / Last 4 | Owner | Account | Account Type | UI Sign Convention |
| :--- | :--- | :--- | :--- | :--- |
| `[CHANGE_ME: Checking *1234]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: Main Checking]` | `Checking` | `Negative (-) -> Debit; Positive (+) -> Credit` |
| `[CHANGE_ME: Rewards Visa *5678]` | `[CHANGE_ME: Primary Owner]` | `[CHANGE_ME: Rewards Visa]` | `Credit Card` | `Positive (+) -> Debit; Negative (-) -> Credit` |
| `[CHANGE_ME: Joint Card *9012]` | `[CHANGE_ME: Joint]` | `[CHANGE_ME: Joint Mastercard]` | `Credit Card` | `Positive (+) -> Debit; Negative (-) -> Credit` |

## 4. Optional Email Receipt Lookup (Strictly Read-Only)

Used by [email_receipt_lookup.md](email_receipt_lookup.md) **only** for multi-purpose merchants and generic payment rails when an email search connector is available:

- `email_lookup_enabled`: `true` *(Used when an email search connector is available; skipped automatically otherwise.)*
- `email_lookback_days_before`: `14`
- `email_lookahead_days_after`: `2`
- `email_sender_queries`:
  - `AMAZON` / `AMZN`: `from:(amazon.com OR amazon.ca OR auto-confirm OR shipment-tracking)`
  - `APPLE.COM/BILL`: `from:(apple.com OR email.apple.com)`
  - `GOOGLE *SERVICES`: `from:(google.com OR payments-noreply@google.com)`
  - `PAYPAL`: `from:(paypal.com OR service@paypal)`
  - `INTERAC E-TRANSFER` / `ZELLE` / `VENMO`: `from:(interac.ca OR zellepay.com OR venmo.com OR [CHANGE_ME: OPTIONAL_BANK_ALERT_SENDER])`
  - `COSTCO` / `WALMART` / `TARGET`: `from:(costco OR walmart OR target)`

