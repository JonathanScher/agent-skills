# Read-Only External Context Enrichment (Email, Grocery Sheet & Calendar)

Use these strictly read-only lookups to disambiguate **Case B** transactions when connectors are available and enabled in [config.md](config.md). Never modify external sheets, emails, or calendar events, and always preserve **1 bank transaction = 1 sheet row**.

## 1. Email Receipt Lookup (`Email Receipt (<=80)`)

Run **only** for exempt multi-purpose retailers (`AMAZON`, `AMZN MKTPLACE`, `COSTCO WHOLESALE`, `WALMART`, `TARGET`, `CANADIAN TIRE`, `DOLLARAMA`) and generic payment/transfer rails (`PAYPAL`, `APPLE.COM/BILL`, `GOOGLE *SERVICES`, `INTERAC E-TRANSFER`, `ZELLE`, `VENMO`) when `email_lookup_enabled: true`:

1. **Bounded query:** Combine the matching `email_sender_queries` filter from [config.md](config.md) with `after:<Date - 14d> before:<Date + 2d>` and exact amount (`"62.40" OR "62,40"`). Inspect at most the **top 3–5** messages.
2. **Amazon split-shipment priority:** Check **shipment/dispatch emails** (`"Shipped"` / `"Expédié"`) matching the billed total within `±0.05` first; fall back to order confirmations (`"Ordered"` / `"Commandé"`) only when a single-shipment order total matches within `±0.05`.
3. **Scoring & `[item cue]`:**
   - *Single-category or `>= 70%` dominant pre-tax item share:* Map to [taxonomy.md](taxonomy.md), append a 2–5 word cue (`AMAZON.CA*2K9P1 [Dry cat food]` or `[Dry cat food + misc]`, zero PII/order IDs), set `confidence` to `70`–`80` (**hard ceiling `80`**), `Source: Email Receipt (<=80)`.
   - *Mixed box (`< 70%` dominant share):* Map to largest value share, append `[<top cue> + mixed]`, cap **`confidence <= 65`**, and flag in the chat footer.
   - *Redacted (`Order #` only), conflicting duplicate amounts, or unmatched:* Leave `Description` untouched and continue to Section 2 or unitemized fallback.

## 2. `Grocery Receipts Log` Sheet Cross-Check (`Context Match (<=80)`)

For in-store superstore or warehouse charges (`COSTCO WHOLESALE`, `WALMART`, `TARGET`) with no email receipt match, when `grocery_receipts_sheet_name` or `grocery_receipts_sheet_id` in [config.md](config.md) is configured (not `[CHANGE_ME]` or `None`):

1. **Bounded read:** Read only rows within `Date - 1d` through `Date + 1d` from `grocery_receipts_tab` (never modify that workbook).
2. **Store & basket-share check:** Sum `Price` for rows matching the store (`Shop`) on that trip (allowing up to `+20%` tax/deposit headroom on `Debit` when receipt rows store pre-tax prices):
   - *Food basket covers `>= 70%` of `Debit`:* Assign `Essential Living | Groceries`, append `[Grocery log match]`, set `confidence` to `75`–`80`, `Source: Context Match (<=80)`.
   - *Partial food match (`< 70%` of `Debit`, e.g., small grocery list inside a large warehouse bill):* Append `[Groceries + non-food]`, cap **`confidence <= 65`**, and flag in the chat footer.
   - *No matching trip in `Grocery Receipts Log`:* Treat as non-grocery or unlogged run and fall back to the unitemized `<= 60` cap.

## 3. Google Calendar Context (`Context Match (<=80)`)

When `calendar_lookup_enabled: true` and a calendar connector is available, query events covering `Date - 1d` through `Date + 1d` **only** for cryptic/ambiguous descriptors (numbered corporations, `SQ *` terminals, unfamiliar practitioners/clinics, municipal/parking lines) or charges outside `home_city_or_region`:

1. **Multi-day trip / vacation window:** If an all-day or multi-day travel event (`>= 2` days or away-from-home trip title) spans `Date`, route non-recurring out-of-town dining, lodging, transit, fuel, tolls, and attractions to `Discretionary | Travel & Vacations`, append `[Trip: <short destination/cue>]`, and set `confidence` to `75`–`80` (`Context Match (<=80)`). Keep recurring home bills/subscriptions that post during a trip in their normal categories.
2. **Same-day appointment correlation:** If a calendar event on `Date` (or `Date - 1d` for next-day posting) clearly aligns with the merchant type (e.g., dental, physio/medical, vet, haircut, auto service, daycare), map to the matching pair in [taxonomy.md](taxonomy.md), append a generic non-PII cue (`[Calendar: Dental visit]`, never private names or medical notes), and set `confidence` to `75`–`80` (`Context Match (<=80)`).
3. **No match:** Leave `Description` untouched and fall back to web search / standard Case B rules.
