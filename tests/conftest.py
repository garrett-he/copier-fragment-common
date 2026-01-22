"""Test fixtures and configuration."""

from __future__ import annotations

from random import randint
from typing import TYPE_CHECKING, Any

import pytest
from chance import chance

if TYPE_CHECKING:
    from pytest_copie.plugin import Copie, Result


@pytest.fixture(scope='session')
def copie_answers() -> dict[str, Any]:
    """Session-scoped copie answers."""
    return {
        'license_type': chance.pickone(
            [
                'Apache-2.0',
                'BSD-3-Clause',
                'GPL-3.0-or-later',
                'LGPL-3.0-or-later',
                'MIT',
                'MITNC',
                'MPL-2.0',
                'Proprietary',
                'Unlicense',
            ]
        ),
        'license_holder': chance.name(),
        'license_email': chance.email(),
        'license_year': str(randint(2000, 2026)),
        'project_name': f'{chance.word().lower()}-{chance.word().lower()}',
        'project_description': chance.sentence(words=5),
        'vcs_git_init': True,
        'vcs_github_path': f'{chance.word().lower()}/{chance.word().lower()}',
    }


@pytest.fixture(scope='session')
def copie_result(
    copie_session: Copie,
    copie_answers: dict[str, str],
) -> Result:
    """Generate the project once per session with default answers."""
    result = copie_session.copy(extra_answers=copie_answers)
    assert result.exit_code == 0, f'Project generation failed: {result.exception}'
    assert result.exception is None
    assert result.project_dir is not None and result.project_dir.is_dir()
    return result
