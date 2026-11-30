# Transaction Taxonomy & Merchant Disambiguation

Every logged transaction must use an exact `(Master Category, Sub Category)` pair from the table below. Never invent new labels, translate strings, or swap `Master Category` and `Sub Category`.

## 1. Allowed Taxonomy (39 Pairs)

| Master Category | Sub Category |
| :--- | :--- |
| Housing & Utilities | Rent / Mortgage |
| Housing & Utilities | Property Tax |
| Housing & Utilities | Home / Tenant Insurance |
| Housing & Utilities | Electricity / Gas |
| Housing & Utilities | Water / Municipal Services |
| Housing & Utilities | Internet / Home Telecom |
| Housing & Utilities | Home Maintenance & Repairs |
| Transportation | Auto Payment / Lease |
| Transportation | Auto Insurance |
| Transportation | Fuel / Charging |
| Transportation | Public Transit / Rideshare |
| Transportation | Maintenance & Repairs |
| Transportation | Parking & Tolls |
| Essential Living | Groceries |
| Essential Living | Healthcare & Pharmacy |
| Essential Living | Health & Dental Insurance |
| Essential Living | Childcare & Education |
| Essential Living | Personal Care & Hygiene |
| Essential Living | Pet Care & Veterinary |
| Discretionary | Dining Out & Cafes |
| Discretionary | Entertainment & Hobbies |
| Discretionary | Subscriptions & Streaming |
| Discretionary | Shopping & Apparel |
| Discretionary | Electronics & Tech |
| Discretionary | Travel & Vacations |
| Financial Goals | Emergency Fund |
| Financial Goals | Retirement Investments |
| Financial Goals | Tax-Advantaged Accounts |
| Financial Goals | High-Yield Savings |
| Financial Goals | Debt Repayment (Principal) |
| Sinking Funds | Annual / Periodic Fees |
| Sinking Funds | Gifts & Celebrations |
| Sinking Funds | Major Household Purchases |
| Income & Transfers | Primary Income |
| Income & Transfers | Secondary / Side Income |
| Income & Transfers | Investment Returns |
| Income & Transfers | Internal Transfer |
| Income & Transfers | Reimbursement / Refund |
| Other | Unknown |

## 2. Category Disambiguation Rules

- **Credit card payments & inter-account moves:** Map routine monthly credit-card payoffs or transfers between your own accounts to `Income & Transfers | Internal Transfer`. Map extra principal paydowns on carried debt or loans to `Financial Goals | Debt Repayment (Principal)`.
- **Refunds & reimbursements:** Map retail refunds, chargebacks, and expense reimbursements to `Income & Transfers | Reimbursement / Refund` as a positive `Credit` (never a negative `Debit` and never `Primary Income`).
- **Annual fees & memberships:** Map credit-card annual fees and warehouse club membership fees to `Sinking Funds | Annual / Periodic Fees`.
- **Veterinary & pet care:** Map vet clinics, pet food, pet supplies, and pet prescriptions to `Essential Living | Pet Care & Veterinary`.
- **Amortizing loan & mortgage splits:**
  - Scheduled loan payment screenshots exposing both `Total Payment` and `Interest` (or `Principal`) emit **2 `Debit` rows** summing exactly to `Total Payment`: **Interest** -> `Housing & Utilities | Rent / Mortgage`; **Principal** -> `Financial Goals | Debt Repayment (Principal)`.
  - Standalone lump-sum prepayments (`Prepay` / zero-interest extra payment) emit **1 `Debit` row** -> `Financial Goals | Debt Repayment (Principal)`.
  - When the loan account is logged in the sheet, pair the matching `Total Payment` withdrawal on the funding Checking account (`0–3` days) to `Income & Transfers | Internal Transfer` so the payment is never double-counted; map a Checking mortgage withdrawal directly to `Housing & Utilities | Rent / Mortgage` only when the loan account itself is not logged.

## 3. Multi-Purpose Merchant & Generic Rail Exemptions

General marketplaces, big-box superstores, and peer/rail descriptors span many spending categories, so copying the most recent historical category at `98`–`99` confidence creates silent misclassifications.

- **Exempt from Case A (`-1`) historical chaining:**
  - **Marketplaces & superstores:** `AMAZON`, `AMZN MKTPLACE`, `COSTCO WHOLESALE`, `WALMART`, `TARGET`, `CANADIAN TIRE`, `DOLLARAMA`.
  - **Generic payment/transfer rails:** `INTERAC E-TRANSFER`, `ZELLE`, `VENMO`, `PAYPAL` (without an identifiable merchant suffix), `APPLE.COM/BILL`, `GOOGLE *SERVICES`, `ATM WITHDRAWAL`.
- **Rule when unitemized:** Unless the user explicitly states what was purchased or transferred (or a specific rule in `Rules` applies), first run the read-only enrichment checks in [context_enrichment.md](context_enrichment.md) (email receipt lookup, `Grocery Receipts Log` cross-check for in-store superstores, and cross-account transfer pairing — `confidence` `70`–`80` for single/dominant `>= 70%` matches; `<= 65` for `< 70%` mixed baskets). Only when context lookups are unavailable, redacted, or unmatched, classify via **Case B** and cap confidence at **`<= 60`** (or `Other | Unknown` with **`confidence <= 25`** for bare transfers or ATM withdrawals with no counterparty or memo clue).
- **Single-purpose sub-brand exception:** Distinct single-purpose sub-brands **do** qualify for **Case A (`-1`)** historical matching:
  - `COSTCO GAS` -> `Transportation | Fuel / Charging`
  - `AMAZON PRIME` / `PRIME VIDEO` -> `Discretionary | Subscriptions & Streaming`
  - `UBER EATS` -> `Discretionary | Dining Out & Cafes`
  - `UBER *TRIP` -> `Transportation | Public Transit / Rideshare`
