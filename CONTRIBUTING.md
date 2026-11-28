# Contributing to `agent-skills`

Thank you for contributing! Every skill in this repository follows the [Agent Skills open specification](https://agentskills.io/specification) so it works seamlessly with Gemini CLI, Antigravity, and any compatible AI coding agent.

## Workflow

1. **Scaffold a new skill**
   ```bash
   python3 scripts/new_skill.py my-new-skill \
     --description "Describe what the skill does and when to trigger it." \
     --with-scripts \
     --with-references
   ```
2. **Author `skills/my-new-skill/SKILL.md`**
   - Follow the [Authoring Guide](docs/authoring-guide.md).
   - Keep `SKILL.md` under 500 lines and offload deep details to `references/`.
   - Ensure all relative links stay inside `skills/my-new-skill/`.
3. **Test locally with Gemini**
   ```bash
   gemini skills link ./skills/my-new-skill
   ```
   Then run `/skills reload` and `/skills list` in Gemini CLI and test with a realistic prompt.
4. **Validate and sync the catalog**
   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/validate_skills.py --include-templates
   python3 scripts/generate_catalog.py
   ```
5. **Open a Pull Request**
   - Fill out the PR checklist and ensure the `Validate Skills` GitHub Actions workflow passes.
