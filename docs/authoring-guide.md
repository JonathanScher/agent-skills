# Skill Authoring Guide

This guide summarizes best practices for writing high-signal, portable skills in `JonathanScher/agent-skills` following the [Agent Skills specification](https://agentskills.io/specification).

## 1. Anatomy of a Skill

```text
skills/<skill-name>/
├── SKILL.md          # Required: YAML frontmatter + concise playbook (< 500 lines)
├── scripts/          # Optional: deterministic CLI helpers (--help, non-interactive)
├── references/       # Optional: deep docs, schemas, rubrics loaded on demand
└── assets/           # Optional: templates, sample configs, static files
```

## 2. Writing a High-Precision `description`

At startup, Gemini only loads each skill's `name` and `description` (~100 tokens). Full instructions are loaded only when a user request matches `description`.

- **State what it does AND when to trigger it** using the exact phrasing a user would type.
- **Avoid vague summaries** like `"Helps with code"` — prefer `"Review TypeScript pull requests for N+1 queries, missing error handling, and test coverage when asked to audit a PR or diff."`

## 3. Progressive Disclosure

Keep `SKILL.md` lean and actionable:
1. **Metadata (`name`, `description`)**: Always in context.
2. **`SKILL.md` body (< 500 lines)**: Core workflow, decision rules, and pointers to bundled files.
3. **`references/` & `scripts/`**: Loaded or executed only when needed.

## 4. Self-Containment Rule

Users often install a single skill folder into `.gemini/skills/<skill-name>/`.
- Always link using relative paths inside the skill folder: `[references/api.md](references/api.md)`.
- Never link via `../` to files outside `skills/<skill-name>/`.

## 5. Testing Locally with Gemini CLI

```bash
# Link your skill during development
gemini skills link ./skills/<skill-name>
```

Inside Gemini CLI:
1. Run `/skills reload` and `/skills list` to confirm discovery.
2. Send a realistic prompt and verify Gemini prompts for activation consent.
3. Confirm bundled scripts run cleanly without interactive prompts.
