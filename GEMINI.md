@AGENTS.md

# Gemini-Specific Guidance

This repository is optimized for **Gemini CLI**, **Gemini Code Assist**, and **Google Antigravity**.

## Local Testing in Gemini CLI

1. Link a skill locally while developing:
   ```bash
   gemini skills link ./skills/<skill-name>
   ```
2. Inside an active Gemini CLI session, reload and verify discovery:
   ```text
   /skills reload
   /skills list
   ```
3. Prompt Gemini with a realistic user request that matches the skill's `description` and confirm that:
   - Gemini asks for activation consent for the expected skill.
   - All relative paths (`references/...`, `scripts/...`) resolve cleanly inside the skill folder.
   - Any bundled scripts run deterministically without prompting for missing flags.
