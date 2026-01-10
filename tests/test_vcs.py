"""Integration tests for git repository initialization (vcs_git_init)."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_copie.plugin import Copie


def _git(*args: str, cwd: Path) -> str:
    """Run a git command in `cwd` and return its stripped stdout."""
    completed = subprocess.run(
        ['git', *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return completed.stdout.strip()


@pytest.mark.parametrize('vcs_git_init', [True, False])
def test_vcs_git_init(
    copie: Copie,
    copie_answers: dict[str, str],
    vcs_git_init: bool,
) -> None:
    """Verify git repo initialization and the origin remote for both vcs_git_init values."""
    answers = {**copie_answers, 'vcs_git_init': vcs_git_init}
    result = copie.copy(extra_answers=answers)

    assert result.exit_code == 0
    assert result.exception is None
    assert result.project_dir is not None and result.project_dir.is_dir()

    project_dir = result.project_dir
    git_dir = project_dir / '.git'

    if vcs_git_init:
        # A git repository must have been initialized.
        assert git_dir.exists(), 'Expected .git directory after vcs_git_init=True'
        assert _git('rev-parse', '--is-inside-work-tree', cwd=project_dir) == 'true'

        # The origin remote must point to the expected github URL.
        expected_remote = f'git@github.com:{answers["vcs_github_path"]}.git'
        actual_remote = _git('remote', 'get-url', 'origin', cwd=project_dir)
        assert actual_remote == expected_remote, (
            f'origin remote mismatch: expected {expected_remote!r}, got {actual_remote!r}'
        )
    else:
        # No git repository should have been initialized.
        assert not git_dir.exists(), 'Expected no .git directory after vcs_git_init=False'
