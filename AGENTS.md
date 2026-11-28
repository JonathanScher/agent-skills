# Repository Agent Instructions

This repository (`JonathanScher/agent-skills`) is a library of portable AI Agent Skills conforming to the **[Agent Skills open specification](https://agentskills.io/specification)**.

When creating, editing, or reviewing skills in this repository, follow these rules strictly.

## Repository Layout

```text
agent-skills/
├── AGENTS.md                 # Canonical instructions for AI agents working in this repo
├── GEMINI.md                 # Persistent context for Gemini CLI & Antigravity
├── README.md                 # Overview, installation guide, and auto-generated catalog
├── CONTRIBUTING.md           # Contributor workflow
├── SECURITY.md               # Security & trust guidelines for executable skills
├── docs/
│   └── authoring-guide.md    # Skill design & progressive disclosure guide
├── scripts/
│   ├── new_skill.py          # Scaffold a new skill in skills/<skill-name>/
│   ├── validate_skills.py    # Validate spec compliance, links, and line budgets
│   └── generate_catalog.py   # Sync the skills table in README.md
├── templates/
│   └── skill-template/       # Reference template (not an installable skill)
├── skills/                   # Installable skills live here: skills/<skill-name>/SKILL.md
└── tests/                    # Automated unit tests for repository tooling
```

## Skill Authoring Rules

1. **One folder per skill under `skills/`**:
   - Every skill lives at `skills/<skill-name>/SKILL.md`.
   - Optional subdirectories: `scripts/`, `references/`, `assets/`.
2. **Valid YAML Frontmatter** (required in `SKILL.md`):
   - `name`: 1–64 chars, lowercase alphanumeric and single hyphens only (`^[a-z0-9]+(-[a-z0-9]+)*$`), and **must match** the parent folder name.
   - `description`: 1–1024 chars. State both **what** the skill does and **when** an agent should activate it, using natural task phrasing.
   - Optional standard fields: `license`, `compatibility`, `metadata`, `allowed-tools`.
3. **Self-Containment (Critical)**:
   - Skills are often installed individually into `.gemini/skills/<skill-name>/` or `~/.gemini/skills/<skill-name>/`.
   - **Never** reference files outside `skills/<skill-name>/` using `../` relative links. Every script, reference, or asset used by a skill must live inside that skill's own directory.
4. **Progressive Disclosure**:
   - Keep `SKILL.md` focused and under **500 lines**.
   - Move lengthy reference documentation, schemas, or examples into `references/`.
   - Move deterministic, repeatable operations into `scripts/` with `--help` support.
5. **Security**:
   - Never include hardcoded secrets, tokens, or private endpoints.
   - Treat `scripts/` as production code: validate inputs, avoid shell injection, and document required tools/permissions.

> **Tip:** When compiling a recurring workflow into a new skill or auditing an existing one, use [`skills/skill-compiler/SKILL.md`](skills/skill-compiler/SKILL.md).

## Required Verification Before Committing

Run these commands from the repository root after any change:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_skills.py --include-templates
python3 scripts/generate_catalog.py
python3 scripts/generate_catalog.py --check
```
