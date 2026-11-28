---
name: skill-compiler
description: Compiles a recurring workflow or business need into a modular agent skill (core instructions, external reference files, and an eval suite). Use when creating, refactoring, structuring, or auditing an agent skill. Do NOT trigger for one-off prompts, prompt-engineering theory questions, or executing an existing skill.
license: MIT
metadata:
  author: JonathanScher
  version: "1.0.0"
---

# skill-compiler

Compiles a raw workflow into a modular agent skill: deterministic in structure, flexible in execution.

## When to Trigger

- Building a new skill from a recurring workflow or task.
- Refactoring, splitting, or auditing an existing skill that has grown bloated or unreliable.
- Packaging a skill into a clean, version-controlled repository layout (e.g., GitHub).

## Core Principles

- **Write for token attention, not human readers:** Use imperative verbs, short directives, and zero filler. Every sentence must change model behavior.
- **Decouple logic from volatile data:** Move changing lists (prices, taxonomies, schedules, personal constraints) into external `.md` or `.json` files loaded on demand. Keep `SKILL.md` strictly for routing and decision rules.
- **Enforce the code-vs-prompt boundary:** Offload exact arithmetic, strict sorting, and rigid schema validation to scripts or tools. Reserve natural language for judgment calls and ambiguity.

## Sequential Workflow

### Phase 1: Contract Extraction

1. Read [references/interview_grid.md](references/interview_grid.md).
2. Extract any contract already implied by the user's request.
3. Ask only for missing contracts in a single grouped message (max 4 questions). Propose a sensible default for each so the user can reply "OK" with zero friction.
4. Do not proceed to Phase 2 until the trigger boundary and output schema are locked.

### Phase 2: Archetype Routing & Modular Split

1. Read [references/archetypes.md](references/archetypes.md) and assign the primary archetype (ETL/Logger, Constraint Optimizer, Auditor/Gatekeeper, or Hybrid).
2. Present the target file tree before writing code or prose: explicitly separate core logic (`SKILL.md`) from externalized reference/config files.

### Phase 3: Attention-Budget Compilation

Draft the skill files under these constraints:

- **Frontmatter:** State explicit positive triggers and at least two negative exclusions ("Do NOT trigger for...").
- **Attention budget:** Keep `SKILL.md` under 800 words (excluding examples). Split secondary procedures into on-demand files if it grows larger.
- **Negative constraints:** Explicitly forbid failure modes (e.g., never fabricate missing values, never overwrite existing rows without confirmation).
- **Schema anchoring:** End `SKILL.md` with 1 or 2 concrete Input/Output examples covering the happy path and one ambiguous edge case.

### Phase 4: Eval Suite (TDD) & Pre-Flight Audit

1. Generate `tests.md` with 3 eval cases:
   - **Nominal:** Clean input, exact expected output.
   - **Noisy / Edge:** Missing, contradictory, or ambiguous data.
   - **Negative trigger:** Adjacent query that must NOT activate the skill.
2. Run [references/audit_checklist.md](references/audit_checklist.md) against your own output.
3. Fix any **BLOCKING** failure before presenting the skill. Never ship a skill with an unresolved blocking fail.

### Phase 5: Delivery & Handoff

Once the audit passes, execute the requested output mode (default: display files and offer to save):

- **Active skill:** Save `SKILL.md` and all companion files directly for immediate use.
- **Repo-ready export:** Strip personal data into a generic `config.example.md` template and output a commit-ready directory structure.
- **Cold-start reminder:** Prompt the user to run the 3 cases from `tests.md` in a fresh, empty session to catch context bias and format drift.

## Scope & Uncertainty Rules

- If a request bundles two independent workflows (e.g., data ingestion + strategic reporting), propose splitting them into two separate skills instead of a monolith.
- If the user insists on hardcoding personal data, allow it only for strictly private skills and flag the portability trade-off.

## Anchoring Example (Phase 1)

**User input:**
"Build me a skill to track maintenance for my house and two cars."

**Expected compiler output:**
Detected: recurring asset tracking (home + vehicles), likely **ETL / Logger** archetype. Confirm or override these defaults to lock the 4 contracts:

1. **Negative trigger:** Stay inactive for general DIY or auto-repair questions unrelated to your maintenance log. *(Default: OK)*
2. **Source of truth:** Dedicated Google Sheet with separate tabs per asset (`Home`, `Vehicles`). *(Default: Google Sheets, or text-only output?)*
3. **Output schema:** `Date | Asset | Category | Task | Odometer/Meter | Cost | Next Due`. *(Default: 7-column schema)*
4. **Uncertainty policy:** If cost or odometer reading is missing, log the row with a `[TBD]` flag instead of blocking. *(Default: flag, don't block)*

Reply "OK" to move to Phase 2, or specify only the numbers to change.

## Self-Evaluation

For cold-start verification of `skill-compiler` itself, see [references/tests.md](references/tests.md).
