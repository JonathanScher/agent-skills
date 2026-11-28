#!/usr/bin/env python3
"""Scaffold a new agentskills.io-compliant skill under skills/<skill-name>/."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def create_skill(
    repo_root: Path,
    name: str,
    description: str,
    author: str = "JonathanScher",
    with_scripts: bool = False,
    with_references: bool = False,
) -> Path:
    """Create a new skill directory and starter files."""
    if not NAME_PATTERN.match(name) or len(name) > 64:
        raise ValueError(
            f"Invalid skill name {name!r}: must be 1-64 chars matching ^[a-z0-9]+(-[a-z0-9]+)*$."
        )

    skill_dir = repo_root / "skills" / name
    if skill_dir.exists():
        raise FileExistsError(f"Skill directory already exists: {skill_dir}")

    skill_dir.mkdir(parents=True, exist_ok=False)

    title = " ".join(word.capitalize() for word in name.split("-"))
    desc_clean = description.strip().replace('"', '\\"')

    resource_lines: list[str] = []
    if with_references:
        ref_dir = skill_dir / "references"
        ref_dir.mkdir()
        (ref_dir / "reference.md").write_text(
            f"# {title} Reference\n\nAdd detailed rules, schemas, or examples here.\n",
            encoding="utf-8",
        )
        resource_lines.append(
            "- [references/reference.md](references/reference.md) — Detailed reference notes."
        )

    if with_scripts:
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir()
        script_file = scripts_dir / "run.py"
        script_file.write_text(
            '#!/usr/bin/env python3\n'
            f'"""Helper script for the {name} skill."""\n\n'
            "from __future__ import annotations\n\n"
            "import argparse\n"
            "import sys\n\n\n"
            "def main() -> int:\n"
            f'    parser = argparse.ArgumentParser(description="Helper for {name}.")\n'
            "    parser.parse_args()\n"
            '    print("OK")\n'
            "    return 0\n\n\n"
            'if __name__ == "__main__":\n'
            "    sys.exit(main())\n",
            encoding="utf-8",
        )
        script_file.chmod(0o755)
        resource_lines.append(
            "- [scripts/run.py](scripts/run.py) — Deterministic helper script (`python3 scripts/run.py --help`)."
        )

    resources_section = ""
    if resource_lines:
        resources_section = "\n## Bundled Resources\n\n" + "\n".join(resource_lines) + "\n"

    skill_md_content = (
        f"---\n"
        f"name: {name}\n"
        f'description: "{desc_clean}"\n'
        f"license: MIT\n"
        f"metadata:\n"
        f"  author: {author}\n"
        f'  version: "0.1.0"\n'
        f"---\n\n"
        f"# {title}\n\n"
        f"## When to Use\n\n"
        f"- Describe the exact user request or scenario that should trigger this skill.\n\n"
        f"## Workflow\n\n"
        f"1. Gather required context before making changes.\n"
        f"2. Follow deterministic steps and verify the output.\n"
        f"{resources_section}"
    )

    (skill_dir / "SKILL.md").write_text(skill_md_content, encoding="utf-8")
    return skill_dir


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new skill in skills/<skill-name>/."
    )
    parser.add_argument("name", help="Skill name (lowercase alphanumeric and hyphens).")
    parser.add_argument(
        "--description",
        default="Describe what this skill does and when Gemini should activate it.",
        help="Skill trigger description for SKILL.md frontmatter.",
    )
    parser.add_argument(
        "--author",
        default="JonathanScher",
        help="Author name for metadata (default: JonathanScher).",
    )
    parser.add_argument(
        "--with-scripts",
        action="store_true",
        help="Include a starter scripts/run.py file.",
    )
    parser.add_argument(
        "--with-references",
        action="store_true",
        help="Include a starter references/reference.md file.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: auto-detected).",
    )
    args = parser.parse_args()

    try:
        created = create_skill(
            repo_root=args.root.resolve(),
            name=args.name,
            description=args.description,
            author=args.author,
            with_scripts=args.with_scripts,
            with_references=args.with_references,
        )
    except (ValueError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created skill scaffold at {created}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
