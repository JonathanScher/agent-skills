#!/usr/bin/env python3
"""Validate Agent Skills against the agentskills.io specification."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
MAX_SKILL_LINES = 500
MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024

LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and (
        (value[0] == '"' and value[-1] == '"')
        or (value[0] == "'" and value[-1] == "'")
    ):
        return value[1:-1]
    return value


def _parse_yaml_fallback(raw_yaml: str) -> dict[str, Any]:
    """Parse a minimal YAML subset (scalars, block scalars, one-level maps)."""
    data: dict[str, Any] = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in line or line.startswith((" ", "\t")):
            raise ValueError(f"Unsupported YAML syntax near line: {line!r}")

        key, rest = line.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if rest in (">", "|", ">-", "|-"):
            block_lines: list[str] = []
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if next_line.strip() == "":
                    block_lines.append("")
                    i += 1
                    continue
                if next_line.startswith((" ", "\t")):
                    block_lines.append(next_line.lstrip())
                    i += 1
                    continue
                break
            joiner = " " if rest.startswith(">") else "\n"
            data[key] = joiner.join(part for part in block_lines).strip()
            continue

        if rest == "":
            nested: dict[str, str] = {}
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if not next_line.strip() or next_line.strip().startswith("#"):
                    i += 1
                    continue
                if next_line.startswith((" ", "\t")) and ":" in next_line:
                    nkey, nval = next_line.strip().split(":", 1)
                    nested[nkey.strip()] = _strip_quotes(nval)
                    i += 1
                    continue
                break
            data[key] = nested
            continue

        data[key] = _strip_quotes(rest)
        i += 1

    return data


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Extract and parse YAML frontmatter and Markdown body from SKILL.md."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening '---' YAML frontmatter delimiter.")

    end_index: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_index = idx
            break

    if end_index is None:
        raise ValueError("Missing closing '---' YAML frontmatter delimiter.")

    raw_yaml = "\n".join(lines[1:end_index])
    body = "\n".join(lines[end_index + 1 :])

    try:
        import yaml  # type: ignore

        parsed = yaml.safe_load(raw_yaml)
    except ImportError:
        parsed = _parse_yaml_fallback(raw_yaml)

    if not isinstance(parsed, dict):
        raise ValueError("Frontmatter must deserialize to a YAML mapping/object.")

    return parsed, body


def _iter_non_code_lines(text: str) -> list[str]:
    """Return lines outside fenced ``` or ~~~ code blocks."""
    result: list[str] = []
    in_fence = False
    fence_char = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_char = marker
            elif marker == fence_char:
                in_fence = False
            continue
        if not in_fence:
            result.append(line)
    return result


def validate_skill_dir(skill_dir: Path) -> tuple[list[str], list[str]]:
    """Validate a single skill directory. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{skill_dir}: missing required SKILL.md file.")
        return errors, warnings

    content = skill_md.read_text(encoding="utf-8")
    line_count = len(content.splitlines())
    if line_count > MAX_SKILL_LINES:
        warnings.append(
            f"{skill_md}: {line_count} lines exceeds recommended {MAX_SKILL_LINES}-line budget; "
            "consider moving details to references/."
        )

    try:
        frontmatter, body = parse_frontmatter(content)
    except Exception as exc:
        errors.append(f"{skill_md}: invalid frontmatter ({exc}).")
        return errors, warnings

    unknown_keys = sorted(set(frontmatter.keys()) - ALLOWED_FRONTMATTER_KEYS)
    if unknown_keys:
        errors.append(
            f"{skill_md}: unknown frontmatter key(s): {', '.join(unknown_keys)}. "
            f"Allowed: {', '.join(sorted(ALLOWED_FRONTMATTER_KEYS))}."
        )

    name = frontmatter.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{skill_md}: 'name' is required and must be a non-empty string.")
    else:
        if len(name) > MAX_NAME_LENGTH:
            errors.append(
                f"{skill_md}: 'name' length ({len(name)}) exceeds {MAX_NAME_LENGTH} characters."
            )
        if not NAME_PATTERN.match(name):
            errors.append(
                f"{skill_md}: 'name' ({name!r}) must match ^[a-z0-9]+(-[a-z0-9]+)*$."
            )
        if name != skill_dir.name:
            errors.append(
                f"{skill_md}: 'name' ({name!r}) must match parent directory name ({skill_dir.name!r})."
            )

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(
            f"{skill_md}: 'description' is required and must be a non-empty string."
        )
    else:
        desc_clean = description.strip()
        if len(desc_clean) > MAX_DESCRIPTION_LENGTH:
            errors.append(
                f"{skill_md}: 'description' length ({len(desc_clean)}) exceeds "
                f"{MAX_DESCRIPTION_LENGTH} characters."
            )
        if len(desc_clean) < 20:
            warnings.append(
                f"{skill_md}: 'description' is very short ({len(desc_clean)} chars); "
                "include clear trigger phrases for Gemini skill routing."
            )

    if not body.strip():
        warnings.append(f"{skill_md}: Markdown body is empty.")

    resolved_root = skill_dir.resolve()
    for line in _iter_non_code_lines(body):
        for match in LINK_PATTERN.finditer(line):
            raw_target = match.group(1).strip()
            if not raw_target or raw_target.startswith(
                ("http://", "https://", "mailto:", "#")
            ):
                continue
            target_path_str = raw_target.split("#", 1)[0]
            if not target_path_str:
                continue
            resolved_target = (skill_dir / target_path_str).resolve()
            try:
                resolved_target.relative_to(resolved_root)
            except ValueError:
                errors.append(
                    f"{skill_md}: relative link {raw_target!r} escapes skill directory "
                    f"(skills must be self-contained)."
                )
                continue
            if not resolved_target.exists():
                errors.append(
                    f"{skill_md}: broken relative link {raw_target!r} (target does not exist)."
                )

    return errors, warnings


def validate_repository(
    repo_root: Path, include_templates: bool = False
) -> tuple[list[str], list[str], int]:
    """Validate all skills in skills/ and optionally templates/skill-template/."""
    all_errors: list[str] = []
    all_warnings: list[str] = []
    checked_count = 0

    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        all_errors.append(f"Missing skills directory: {skills_dir}")
        return all_errors, all_warnings, checked_count

    for entry in sorted(skills_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            all_errors.append(
                f"{entry}: unexpected file in skills/; each skill must be a directory."
            )
            continue
        checked_count += 1
        errors, warnings = validate_skill_dir(entry)
        all_errors.extend(errors)
        all_warnings.extend(warnings)

    if include_templates:
        template_dir = repo_root / "templates" / "skill-template"
        if template_dir.is_dir():
            checked_count += 1
            errors, warnings = validate_skill_dir(template_dir)
            all_errors.extend(errors)
            all_warnings.extend(warnings)
        else:
            all_errors.append(f"Missing template directory: {template_dir}")

    return all_errors, all_warnings, checked_count


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Agent Skills against the agentskills.io specification."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: auto-detected).",
    )
    parser.add_argument(
        "--include-templates",
        action="store_true",
        help="Also validate templates/skill-template/.",
    )
    args = parser.parse_args()

    errors, warnings, checked = validate_repository(
        args.root.resolve(), include_templates=args.include_templates
    )

    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)

    if errors:
        print(
            f"Validation failed: {len(errors)} error(s) across {checked} skill(s).",
            file=sys.stderr,
        )
        return 1

    print(
        f"Validation passed: {checked} skill(s) checked, 0 errors, {len(warnings)} warning(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
