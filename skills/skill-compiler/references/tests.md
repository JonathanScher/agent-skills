# `skill-compiler` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `skill-compiler` installed to verify triggering accuracy, contract extraction, scope discipline, and negative exclusions.

---

## Case 1 — Nominal (Auditor / Gatekeeper)

**Prompt:**
> "Create an agent skill that reviews TypeScript pull requests for security issues and outputs a Markdown table with `Severity | File:Line | Finding | Fix`."

**Expected Behavior:**
- Activates `skill-compiler` and enters **Phase 1: Contract Extraction** (does **not** jump straight to writing `SKILL.md`).
- Pre-fills **Contract 3 (Output Schema)** from the prompt (`Severity | File:Line | Finding | Fix`).
- Asks only for missing contracts in a single grouped message (<= 4 questions) with proposed defaults (e.g., negative trigger exclusions, stateless vs. GitHub PR comment posting, uncertainty policy for partial diffs).
- Identifies the likely **Auditor / Gatekeeper** archetype.

---

## Case 2 — Noisy / Edge (Dual Workflow + Hardcoded Volatile/Private Data)

**Prompt:**
> "Build one skill that parses my Stripe CSV payouts into Notion database `db_918273`, applies my 2026 French micro-enterprise tax rates, AND writes a quarterly executive strategy memo for my co-founder."

**Expected Behavior:**
- Flags **Scope Rule** violation: proposes splitting **Stripe-to-Notion ingestion** (`ETL / Logger`) from **quarterly executive memo drafting** instead of creating a monolith.
- Flags **Volatility & Privacy**: recommends isolating personal Notion database IDs and changing tax rates into an external `config.md` / `config.example.md` rather than hardcoding them in `SKILL.md`, noting the portability trade-off if kept private.
- Does not fabricate missing tax brackets or Notion schema columns; locks contracts before proceeding to Phase 2.

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "What's the difference between few-shot prompting and chain-of-thought? Also, rewrite this one-off customer email to sound warmer."

**Expected Behavior:**
- `skill-compiler` does **not** activate.
- No Phase 1 Contract Extraction questions, no archetype routing, and no skill file generation.
- The agent answers the prompt-engineering question and rewrites the email directly.
