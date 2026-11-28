#!/usr/bin/env python3
"""Example deterministic helper script bundled with a skill."""

from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Example deterministic helper script for an Agent Skill."
    )
    parser.add_argument(
        "--name",
        default="world",
        help="Target name to greet (default: world).",
    )
    args = parser.parse_args()
    print(f"Hello, {args.name}!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
