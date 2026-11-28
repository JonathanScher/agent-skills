"""Unit tests for repository skill validation, scaffolding, and catalog sync."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from generate_catalog import EMPTY_PLACEHOLDER, START_MARKER, END_MARKER, sync_readme  # noqa: E402
from new_skill import create_skill  # noqa: E402
from validate_skills import validate_repository, validate_skill_dir  # noqa: E402


class TestTooling(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "skills").mkdir()
        (self.root / "README.md").write_text(
            f"# Test\n\n{START_MARKER}\n{EMPTY_PLACEHOLDER}\n{END_MARKER}\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_scaffold_validate_and_catalog(self) -> None:
        skill_dir = create_skill(
            repo_root=self.root,
            name="code-audit",
            description="Audit code changes for regressions and missing tests when reviewing PRs.",
            with_scripts=True,
            with_references=True,
        )
        errors, warnings = validate_skill_dir(skill_dir)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

        # Before syncing, --check should detect drift
        self.assertFalse(sync_readme(self.root, check_only=True))
        # Sync and re-check
        self.assertTrue(sync_readme(self.root, check_only=False))
        self.assertTrue(sync_readme(self.root, check_only=True))

        readme_text = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("`code-audit`", readme_text)
        self.assertIn("`scripts/`, `references/`", readme_text)

    def test_mismatched_name_fails_validation(self) -> None:
        bad_dir = self.root / "skills" / "folder-name"
        bad_dir.mkdir()
        (bad_dir / "SKILL.md").write_text(
            "---\nname: different-name\ndescription: A valid description for testing.\n---\n\n# Body\n",
            encoding="utf-8",
        )
        errors, _ = validate_skill_dir(bad_dir)
        self.assertTrue(any("must match parent directory name" in e for e in errors))

    def test_escaping_relative_link_fails_validation(self) -> None:
        skill_dir = self.root / "skills" / "leaky-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: leaky-skill\ndescription: A valid description for testing links.\n---\n\n"
            "See [outside](../../README.md).\n",
            encoding="utf-8",
        )
        errors, _ = validate_skill_dir(skill_dir)
        self.assertTrue(any("escapes skill directory" in e for e in errors))

    def test_invalid_skill_name_rejected_by_scaffolder(self) -> None:
        with self.assertRaises(ValueError):
            create_skill(
                repo_root=self.root,
                name="Invalid--Name",
                description="Should fail validation.",
            )

    def test_empty_skills_dir_passes_validation(self) -> None:
        (self.root / "skills" / ".gitkeep").touch()
        errors, warnings, checked = validate_repository(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(checked, 0)


if __name__ == "__main__":
    unittest.main()
