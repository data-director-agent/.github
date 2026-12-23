#!/usr/bin/env python3
"""Check that every TODO in a repository names the issue that will resolve it.

Something undecided is marked with a TODO rather than a plausible guess. So that each one has an
owner, a TODO is written with its issue reference directly after it, `TODO(#123)` or
`TODO(#41, #57)`. A bare TODO, or one whose reference is separated from it, is reported.

    scripts/check_todos.py [--exclude PATH ...]

Run it from the root of the repository to check. It reads the files git tracks, except changelogs,
`node_modules` and each `--exclude`: a file, or a folder and everything in it. It prints one
`path:line: text` per problem and exits 1 if there is any.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

# release-please writes each CHANGELOG.md from commit subjects, which may mention the word.
EXCLUDED_NAMES = ("CHANGELOG.md",)
EXCLUDED_DIRS = ("node_modules",)

WORD = re.compile(r"\bTODO\b")
REFERENCED = re.compile(r"TODO\(#\d+(?:, #\d+)*\)")


def unreferenced(line: str) -> bool:
    """Whether `line` holds a TODO without an issue reference."""
    return len(WORD.findall(line)) > len(REFERENCED.findall(line))


def excluded(path: str, extra: Sequence[str] = ()) -> bool:
    """Whether the file at `path` is left out: always, or by one of the `extra` paths."""
    parts = path.split("/")
    return (
        any(path == e.rstrip("/") or path.startswith(e.rstrip("/") + "/") for e in extra)
        or parts[-1] in EXCLUDED_NAMES
        or any(part in EXCLUDED_DIRS for part in parts)
    )


def tracked_files(extra: Sequence[str] = ()) -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True, text=True)
    return [path for path in out.stdout.split("\0") if path and not excluded(path, extra)]


def file_problems(path: str) -> list[str]:
    """`path:line: text` for each unreferenced TODO in the file at `path`."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
        # A binary file, or one deleted or replaced by a directory in the working tree.
        return []
    return [
        f"{path}:{number}: {line.strip()}"
        for number, line in enumerate(text.splitlines(), start=1)
        if unreferenced(line)
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--exclude", nargs="*", default=[], metavar="PATH", help="a file or folder to leave out"
    )
    exclude = parser.parse_args(argv).exclude
    problems = [problem for path in tracked_files(exclude) for problem in file_problems(path)]
    for problem in problems:
        print(problem)
    if problems:
        print(
            f"{len(problems)} TODO(s) without an issue reference; write TODO(#123)",
            file=sys.stderr,
        )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
