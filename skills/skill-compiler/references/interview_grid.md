# Contract Extraction Grid

Rule: Never dump this table to the user. Pre-fill what is already known, then ask only for missing contracts in one message with proposed defaults.

| Contract | What to Lock Down | Targeted Question (if missing) | Proposed Default | Gate |
| :--- | :--- | :--- | :--- | :--- |
| **1. Trigger Boundary** | Activation scope and false positives to avoid. | Which adjacent requests should *not* trigger this skill? | Trigger on explicit action verbs; stay inactive on general questions. | **Blocking** |
| **2. Source of Truth & Tools** | Where state lives (Sheet, local file, none) and read/write tools. | Where is state read from or written to (spreadsheet, file, stateless)? | Stateless (formatted text output only). | **Blocking** |
| **3. Input / Output Schema** | Accepted raw inputs (image, text, CSV) and exact output shape. | What exact output structure do you need (columns, language, density)? | Structured Markdown, user's language, concise with zero preamble. | **Blocking** |
| **4. Uncertainty Policy** | Fallback behavior for missing, noisy, or out-of-bounds inputs. | When data is missing or ambiguous, should I block and ask, or infer with a confidence flag? | Infer if confidence >= 80% with a visible flag; otherwise ask. | Optional |

## Volatility Check (only if dynamic rules are detected)

- "Do these rules (prices, categories, household constraints, seasonal lists) change over time?"
  - If **Yes**: Isolate them into a dedicated external file (`config.md` or `reference.md`) in Phase 2.
