# Structural Archetypes

Select the dominant archetype in Phase 2. If a workflow mixes two archetypes without tight coupling, recommend splitting into two skills.

## 1. ETL / Logger (Structured Ingestion)

- **Use cases:** Meal logging, bank transactions, home/vehicle maintenance, reading notes, workout tracking.
- **Pipeline:** Raw extraction -> Normalization / Taxonomy mapping -> Schema validation -> Write to source of truth.
- **Typical companion files:** `taxonomy.md` (categories and mapping rules), `staples.md` or `schema.md` (frequent items and exact column specs).
- **Mandatory rules:**
  - Set an explicit confidence threshold for inferred fields (e.g., flag `[Verify]` below 80%).
  - Include a correction/undo path for the most recently logged entry.
  - Never overwrite an existing record without explicit confirmation.
- **Common failure mode:** Silently fabricating numbers or inventing off-taxonomy categories to complete a row.

## 2. Constraint Optimizer (Planner / Arbitrator)

- **Use cases:** Multi-store grocery lists, weekly scheduling, budget allocation, trip routing.
- **Pipeline:** Load state & constraints -> Filter by hard vetoes -> Optimize soft preferences -> Output actionable plan.
- **Typical companion files:** `constraints.md` (allergies, budget caps, hard vetoes), `reference_data.md` (seasonality, baseline prices, vendor rules).
- **Mandatory rules:**
  - Rank constraints explicitly: **Hard Vetoes** (safety, allergies, budget caps) strictly override **Soft Preferences** (price, seasonality, convenience).
  - Define an explicit tie-break rule (e.g., minimum % savings required to switch vendors).
  - Briefly justify trade-offs and overrides in the output; skip explanations for obvious picks.
- **Common failure mode:** Blending hard constraints with soft preferences, causing the model to violate a veto to optimize a minor variable.

## 3. Auditor / Gatekeeper (Pass/Fail Evaluator)

- **Use cases:** Code review, executive deck audit, compliance checks, resume or contract review.
- **Pipeline:** Ingest artifact -> Evaluate binary gates (PASS/FAIL) -> Rank findings by severity -> Propose targeted fixes.
- **Typical companion files:** `rubric.md` (weighted criteria or blocking gates), `anti_patterns.md` (known failure signatures).
- **Mandatory rules:**
  - Separate **BLOCKING** failures from **WARNINGS**.
  - Require a cited span (line, section, or exact quote) for every FAIL.
  - Ban generic praise and vague advice (e.g., "improve clarity").
- **Common failure mode:** Sycophantic drift (passing weak work) or unsolicited full rewrites instead of surgical diagnostics.

## 4. Hybrid (Two-Stage Pipeline)

- **Use cases:** Only when Stage A's output feeds directly into Stage B within the same session (e.g., extract statement rows, then audit for anomalies).
- **Mandatory rules:**
  - Insert a mandatory **human-in-the-loop checkpoint** between ingestion/extraction and any destructive or write action.
  - Isolate each stage in its own companion file to protect the attention budget.
