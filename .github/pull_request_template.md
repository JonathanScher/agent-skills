## Summary

<!-- Describe what skill(s) or tooling changes this PR introduces. -->

## Checklist

- [ ] Skill folder lives at `skills/<skill-name>/` with matching `name` in `SKILL.md` frontmatter
- [ ] `description` clearly states both what the skill does and when to trigger it
- [ ] `SKILL.md` is under 500 lines and all relative links stay inside `skills/<skill-name>/`
- [ ] Tested locally in Gemini CLI (`gemini skills link`, `/skills reload`, `/skills list`)
- [ ] Ran `python3 scripts/validate_skills.py --include-templates`
- [ ] Ran `python3 scripts/generate_catalog.py` to update `README.md`
- [ ] Ran `python3 -m unittest discover -s tests -v`
