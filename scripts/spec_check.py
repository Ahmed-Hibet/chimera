#!/usr/bin/env python3
"""
Spec alignment check (Task 3.2).

Verifies that the repository layout and required specification files exist
and are non-empty, so that code can align with specs/ as the source of truth.
Does not implement application logic; no secrets. Exit 0 if pass, 1 if fail.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Required spec files per specs/_meta.md and Task 2.1.
REQUIRED_SPECS = (
    "specs/_meta.md",
    "specs/functional.md",
    "specs/technical.md",
    "specs/openclaw_integration.md",
)

# Directories that must exist for spec-driven layout (skills, tests).
REQUIRED_DIRS = ("specs", "skills", "tests")


def main() -> int:
    root = Path(__file__).resolve().parent.parent

    errors: list[str] = []

    for rel in REQUIRED_DIRS:
        path = root / rel
        if not path.is_dir():
            errors.append(f"Missing required directory: {rel}")

    for rel in REQUIRED_SPECS:
        path = root / rel
        if not path.is_file():
            errors.append(f"Missing required spec file: {rel}")
        elif path.stat().st_size == 0:
            errors.append(f"Spec file is empty: {rel}")

    if errors:
        for msg in errors:
            print(msg, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
