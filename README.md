# Agent Skills

[![Validate Skills](https://github.com/JonathanScher/agent-skills/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/JonathanScher/agent-skills/actions/workflows/validate-skills.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Spec: agentskills.io](https://img.shields.io/badge/Spec-agentskills.io-informational)](https://agentskills.io/specification)

A curated, standards-compliant library of reusable **AI Agent Skills** built on the [Agent Skills open specification](https://agentskills.io/specification), tailored first-class for **Gemini** (Gemini CLI & Google Antigravity) and portable across compatible coding agents.

---

## Skills Catalog

<!-- SKILLS-CATALOG:START -->
| Skill | Description | Bundled |
| :--- | :--- | :--- |
| [`bank-transaction-logger`](skills/bank-transaction-logger/SKILL.md) | Extract bank and credit card transactions from banking app screenshots, statement images, or pasted transaction lines, map each row to a strict two-tier category taxonomy using a sheet Rules tab (pinned at 99), composite historical lookups (with -1 decay), read-only context matching (cross-account transfers, email receipts, grocery receipt sheet, and calendar), or web-assisted inference (capped at 80), and append validated rows to an accounting Google Sheet. Use when asked to log, categorize, or append bank or card transactions into an accounting spreadsheet, or to correct rows logged in the current session. Do NOT trigger for general budgeting or investment advice, historical spending-trend analysis or charts, tax preparation, grocery receipt itemization, or splitting bills without logging to the sheet. | `references/` |
| [`food-intake-logger`](skills/food-intake-logger/SKILL.md) | Log consumed meals, snacks, batch-cooked portions, and nutrition labels from photos or text into a two-tab Google Sheet ("Food Log" and "Staples"), look up saved staples, or correct rows logged earlier in the current day. Do NOT trigger for general nutrition or macro advice, recipe ideation or cooking instructions for unconsumed food, meal planning, grocery list generation, or body-weight tracking. | `scripts/`, `references/` |
| [`grocery-list-builder`](skills/grocery-list-builder/SKILL.md) | Build and optimize weekly multi-store shopping lists from a grocery receipt log, cross-checking recent consumption, parallel household dietary streams (such as gluten-free, dairy-free, or an optional single-member calorie-deficit / high-protein overlay), weekly store promotions (via email and web flyer fallbacks), and regional seasonal produce tiers. Use when asked to plan, generate, or optimize the weekly grocery list. Do NOT trigger for logging grocery receipts into a spreadsheet, logging consumed meals or macros, generating recipes or cooking instructions, or answering standalone nutrition or single-item price questions. | `references/` |
| [`personal-email-writer`](skills/personal-email-writer/SKILL.md) | Draft, reply to, or rewrite personal, household, and administrative emails in French or English using the user's exact writing voice, sentence cadence, punctuation habits, and anti-AI rules across four registers (public bodies / notaries / clinics / insurers, school & daycare, brokers & transaction follow-ups, and English interlocutors). Use when asked to write, answer, or de-smooth a personal or administrative email ("écris un email", "réponds à", "dans mon style", "draft or reply in my voice"). Do NOT trigger for software code, commits or pull requests, technical documentation, workplace or Slack messages with colleagues, blog posts, or general non-email questions. | `references/` |
| [`skill-compiler`](skills/skill-compiler/SKILL.md) | Compiles a recurring workflow or business need into a modular agent skill (core instructions, external reference files, and an eval suite). Use when creating, refactoring, structuring, or auditing an agent skill. Do NOT trigger for one-off prompts, prompt-engineering theory questions, or executing an existing skill. | `references/` |
<!-- SKILLS-CATALOG:END -->

---

## Installation

### Gemini CLI (Recommended)

Install the skills collection or a specific skill from this repository:

```bash
# Install all skills at user scope (~/.gemini/skills/)
gemini skills install https://github.com/JonathanScher/agent-skills.git --path skills

# Install a single skill into the current workspace (.gemini/skills/)
gemini skills install https://github.com/JonathanScher/agent-skills.git --path skills/<skill-name> --scope workspace
```

Verify installation inside Gemini CLI:

```text
/skills list
```

### Cross-Agent CLI (`npx skills`)

If you use the cross-agent `skills` CLI across Gemini CLI, Cursor, Claude Code, or Codex:

```bash
# List available skills in this repository
npx skills add JonathanScher/agent-skills --list

# Install a specific skill for Gemini CLI
npx skills add JonathanScher/agent-skills --skill <skill-name> --agent gemini-cli
```

### Manual Installation

Copy any `skills/<skill-name>/` directory into:
- **User scope** (all projects): `~/.gemini/skills/<skill-name>/`
- **Project scope** (current repo): `.gemini/skills/<skill-name>/`

---

## Authoring New Skills

1. **Scaffold a new skill:**
   ```bash
   python3 scripts/new_skill.py my-skill \
     --description "What this skill does and when Gemini should activate it." \
     --with-scripts \
     --with-references
   ```
2. **Edit `skills/my-skill/SKILL.md`** following the [Authoring Guide](docs/authoring-guide.md) and [AGENTS.md](AGENTS.md).
3. **Link and test locally in Gemini CLI:**
   ```bash
   gemini skills link ./skills/my-skill
   ```
4. **Validate and update this catalog:**
   ```bash
   python3 scripts/validate_skills.py --include-templates
   python3 scripts/generate_catalog.py
   python3 -m unittest discover -s tests -v
   ```

---

## Repository Structure

```text
.
├── .github/                  # CI validation workflow, PR & Issue templates
├── docs/                     # Authoring & progressive disclosure guide
├── scripts/                  # Zero-dependency skill scaffolding, validation & catalog sync
├── skills/                   # Installable skills (skills/<skill-name>/SKILL.md)
├── templates/                # Reference template for new skills
├── tests/                    # Automated unit tests for repository tooling
├── AGENTS.md                 # Conventions for AI agents working in this repo
├── GEMINI.md                 # Persistent Gemini context (@AGENTS.md)
├── CONTRIBUTING.md           # Contributor workflow
├── SECURITY.md               # Security & trust guidelines
└── LICENSE                   # MIT License
```
