# Security Policy

AI Agent Skills are executable operational assets: their instructions shape agent behavior and their bundled `scripts/` can run commands on a developer's machine.

## Guidelines for Authors

- **No secrets or credentials**: Never commit API keys, tokens, passwords, or private internal URLs.
- **Least privilege**: Document any external tools, network access, or destructive actions clearly in `SKILL.md`.
- **Safe scripts**: Validate inputs, avoid `shell=True` with untrusted strings, and prefer explicit CLI arguments over interactive prompts.
- **Self-containment**: Keep all resources within `skills/<skill-name>/` so users can audit a single folder before approving installation.

## Guidelines for Users

- Review `SKILL.md` and any files in `scripts/` before installing or activating third-party skills.
- Use Gemini CLI's workspace scope (`--scope workspace`, `.gemini/skills/`) when evaluating new skills in a repository, and keep activation consent enabled.

## Reporting a Vulnerability

If you discover a security issue in a skill or repository script, please open a private security advisory on GitHub or contact the maintainer directly rather than posting exploit details publicly.
