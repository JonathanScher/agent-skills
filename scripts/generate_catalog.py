#!/usr/bin/env python3
"""Generate or verify the Skills Catalog table in README.md."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from validate_skills import parse_frontmatter

START_MARKER = "<!-- SKILLS-CATALOG:START -->"
END_MARKER = "<!-- SKILLS-CATALOG:END -->"
EMPTY_PLACEHOLDER = (
    "_No skills published yet. Add your first skill with "
    "`python3 scripts/new_skill.py <skill-name>` and run "
    "`python3 scripts/generate_catalog.py`._"
)


def build_catalog_markdown(skills_dir: Path) -> str:
    """Build the Markdown table for all skills under skills/."""
    rows: list[str] = []
    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if entry.name.startswith(".") or not entry.is_dir():
                continue
            skill_md = entry / "SKILL.md"
            if not skill_md.is_file():
                continue
            frontmatter, _ = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            name = str(frontmatter.get("name", entry.name)).strip()
            description = (
                str(frontmatter.get("description", ""))
                .replace("\n", " ")
                .replace("|", "\\|")
                .strip()
            )
            extras = [
                folder
                for folder in ("scripts", "references", "assets")
                if (entry / folder).is_dir()
            ]
            extras_str = ", ".join(f"`{x}/`" for x in extras) if extras else "—"
            rows.append(
                f"| [`{name}`](skills/{entry.name}/SKILL.md) | {description} | {extras_str} |"
            )

    if not rows:
        return EMPTY_PLACEHOLDER

    header = "| Skill | Description | Bundled |\n| :--- | :--- | :--- |"
    return "\n".join([header, *rows])


def sync_readme(repo_root: Path, check_only: bool = False) -> bool:
    """Update README.md catalog section. Returns True if in sync (or updated)."""
    readme_path = repo_root / "README.md"
    if not readme_path.is_file():
        raise FileNotFoundError(f"Missing README.md at {readme_path}")

    content = readme_path.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError(
            f"README.md must contain both {START_MARKER!r} and {END_MARKER!r}."
        )

    before, rest = content.split(START_MARKER, 1)
    _, after = rest.split(END_MARKER, 1)

    catalog_md = build_catalog_markdown(repo_root / "skills")
    new_content = f"{before}{START_MARKER}\n{catalog_md}\n{END_MARKER}{after}"

    if check_only:
        return new_content == content

    readme_path.write_text(new_content, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync the Skills Catalog section in README.md."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether README.md is up to date without modifying it.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: auto-detected).",
    )
    args = parser.parse_args()

    try:
        in_sync = sync_readme(args.root.resolve(), check_only=args.check)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check and not in_sync:
        print(
            "ERROR: README.md Skills Catalog is out of date. "
            "Run 'python3 scripts/generate_catalog.py'.",
            file=sys.stderr,
        )
        return 1

    print("README.md Skills Catalog is up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
