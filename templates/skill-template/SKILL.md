---
name: skill-template
description: Annotated starter template showing how to structure an agentskills.io-compliant skill with progressive disclosure for Gemini.
license: MIT
metadata:
  author: JonathanScher
  version: "0.1.0"
---

# Skill Title

Provide a concise one-sentence summary of what this skill enables the agent to do.

## When to Use

- Describe the primary user intent or workflow that should trigger this skill.
- List key file types, tools, or contexts where this skill applies.

## Workflow

1. **Inspect context**: Gather only the required inputs before modifying files.
2. **Execute deterministically**: Prefer bundled helper scripts in [scripts/example.py](scripts/example.py) for repeatable steps.
3. **Consult deep references only when needed**: Read [references/reference.md](references/reference.md) for edge cases or detailed schemas.
4. **Verify**: Run checks and report concrete results back to the user.

## Bundled Resources

- [references/reference.md](references/reference.md) — Detailed domain rules and edge cases.
- [scripts/example.py](scripts/example.py) — Deterministic helper script (`python3 scripts/example.py --help`).
