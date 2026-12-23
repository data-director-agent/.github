"""The rule in scripts/check_todos.py that every unresolved marker names its issue."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_todos as ct  # noqa: E402

# Built from parts so that this file holds no marker of its own.
T = "TO" + "DO"


@pytest.mark.parametrize(
    "line",
    [
        f"# {T}(#123): settle the numbers",
        f"- {T}(#41, #57): how a steward edits the profile",
        f"(the oversight extension), {T}(#67).",
        f"{T}(#1) and {T}(#2)",
        "no marker here",
        "todo in lower case is ordinary prose",
    ],
)
def test_referenced_or_absent(line: str) -> None:
    assert not ct.unreferenced(line)


@pytest.mark.parametrize(
    "line",
    [
        f"# {T}: settle the numbers",
        f"{T} (#40): a reference after a space",
        f"a profile rule (#40). {T}",
        f"`{T}`",
        f"{T}(#1) and then a bare {T}",
        f"{T}(see #3)",
    ],
)
def test_unreferenced(line: str) -> None:
    assert ct.unreferenced(line)


@pytest.mark.parametrize(
    ("path", "skipped"),
    [
        ("vendor/notes.md", True),
        ("vendor-notes.md", False),
        ("one.md", True),
        ("sdk/CHANGELOG.md", True),
        ("app/web/node_modules/x/README.md", True),
        ("docs/specs/contract.md", False),
    ],
)
def test_excluded(path: str, skipped: bool) -> None:
    assert ct.excluded(path, ["vendor/", "one.md"]) is skipped


def test_main_reads_tracked_files_and_honours_exclude(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "a.md").write_text(f"{T}: vendored\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], check=True)
    (tmp_path / "untracked.md").write_text(f"{T}: not tracked\n", encoding="utf-8")
    assert ct.main([]) == 1
    assert capsys.readouterr().out == f"vendor/a.md:1: {T}: vendored\n"
    assert ct.main(["--exclude", "vendor"]) == 0
