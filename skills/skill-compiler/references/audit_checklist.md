# Pre-Flight Audit Checklist

Score each item PASS or FAIL before delivering the skill. Any **BLOCKING** failure requires an immediate rewrite of the affected section.

## 1. Triggering & Scope

- [ ] **[BLOCKING]** Frontmatter `description` defines both positive activation triggers and explicit negative exclusions.
- [ ] **[BLOCKING]** Single responsibility: no two unrelated workflows stitched into one skill.

## 2. Architecture & Data Separation

- [ ] **[BLOCKING]** No long lookup tables or volatile data hardcoded inside `SKILL.md`.
- [ ] **[WARNING]** Personal data (names, file IDs, private constraints) is isolated in a config block or external file for safe sharing/versioning.
- [ ] **[WARNING]** Tool calls reference functional roles rather than brittle syntax, unless a specific tool is explicitly required.

## 3. Attention Quality

- [ ] **[BLOCKING]** `SKILL.md` stays under 800 words (excluding examples).
- [ ] **[BLOCKING]** Missing or ambiguous input behavior is explicitly defined (no silent hallucinations).
- [ ] **[BLOCKING]** At least 1 concrete Input/Output example anchors schema, tone, and density.
- [ ] **[WARNING]** No complex arithmetic or strict format validation relies solely on natural language when a tool or script can handle it.
- [ ] **[WARNING]** Zero filler ("You are a helpful assistant", "Pay close attention to details"). Every line modifies execution.

## 4. Testability

- [ ] **[BLOCKING]** `tests.md` includes a nominal case, a noisy/edge case, and a negative-trigger case.
- [ ] **[WARNING]** The edge case directly stress-tests the Uncertainty Policy defined in Contract 4.
