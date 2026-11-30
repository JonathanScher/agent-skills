# Scoped Read-Only Email Receipt Lookup

Use this procedure **only** for multi-purpose merchants and generic payment rails listed in [taxonomy.md](taxonomy.md) when `email_lookup_enabled` in [config.md](config.md) is `true` and an email read/search tool is available in the runtime.

## 1. Activation & Read-Only Guardrails

- **Target descriptors only:** Run email lookup strictly for exempt multi-purpose retailers (`AMAZON`, `AMZN MKTPLACE`, `COSTCO WHOLESALE`, `WALMART`, `TARGET`, `CANADIAN TIRE`, `DOLLARAMA`) and generic payment/transfer rails (`PAYPAL`, `APPLE.COM/BILL`, `GOOGLE *SERVICES`, `INTERAC E-TRANSFER`, `ZELLE`, `VENMO`).
- **Skip single-purpose merchants:** Never search email for single-purpose merchants (`METRO`, `SHELL`, `NETFLIX`, local vets, utilities) to preserve speed and privacy.
- **Strictly read-only:** Never draft, send, label, archive, modify, or delete any email.

## 2. Scoped Search Cascade (`[-14d, +2d]` Window)

For each qualifying uncategorized transaction:

1. **Build a bounded query:** Combine the matching `email_sender_queries` filter from [config.md](config.md) with the date window `after:<Date - 14d> before:<Date + 2d>` and the exact billed amount (`Credit` or `Debit` formatted with `.` and `,` variants, e.g., `"62.40" OR "62,40"`).
2. **Bound inspection:** Read at most the **top 3–5** matching candidate messages—never scan the full inbox.
3. **Amazon split-shipment priority:** Retailers like Amazon charge on *shipment*, not order placement, and split multi-item orders into separate charges:
   - First check **shipment/dispatch emails** (`"Shipped"` / `"Expédié"`) whose per-shipment billed total matches the transaction amount within `±0.05`.
   - Fall back to **order confirmations** (`"Ordered"` / `"Commandé"`) only when no shipment email matches and a single-shipment order total matches within `±0.05`.

## 3. Category Mapping, Mixed Boxes & `[item cue]` Formatting

- **Preserve 1:1 bank reconciliation:** Always maintain **1 bank transaction = 1 sheet row**. Never split one card charge into multiple spreadsheet rows.
- **Single-category receipt or transfer memo:**
  - Map to the exact `(Master Category, Sub Category)` in [taxonomy.md](taxonomy.md).
  - Append a concise 2–5 word product or purpose cue in square brackets to `Description` (`AMAZON.CA*2K9P1 [Dry cat food]`, `APPLE.COM/BILL [iCloud+ storage]`, `INTERAC E-TRANSFER [Daycare tuition]`). Never include order IDs, tracking numbers, street addresses, or personal recipient emails/PII in the bracketed cue.
  - Set `confidence` between `70` and `80` (**hard ceiling `80`**—never `> 80`), and report chat `Source` as `Email Receipt (<=80)`.
- **Mixed-category shipment (`2+` categories in one charge):**
  - **Dominant category (`>= 70%` of pre-tax item value):** Assign the dominant `(Master Category, Sub Category)`, append `[<dominant cue> + misc]` to `Description`, and set `confidence` to `70`–`75` (`Email Receipt (<=80)`).
  - **Split box (`< 70%` dominant share, e.g., ~50/50):** Assign the largest value share, append `[<top cue> + mixed]`, cap **`confidence <= 65`**, and flag the mixed-category charge in the chat footer.

## 4. Graceful Degradation

Leave `Description` untouched and fall back to standard unitemized Case B rules (`confidence <= 60` for marketplaces; `Other | Unknown` at `confidence <= 25` for bare transfers) whenever:

- No email read/search tool is connected or `email_lookup_enabled` is `false`.
- No email within `[-14d, +2d]` matches the transaction amount within `±0.05`.
- Matching emails redact item titles (showing only `Order #...` with no product name or memo).
- Two or more distinct orders in the window share the exact same amount (`±0.05`) with conflicting categories and cannot be disambiguated by shipment date.
