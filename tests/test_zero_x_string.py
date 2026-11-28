# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""version.zero_x_string: stored old-scheme versions in their 0.x form (v1.0 plan, step 3)."""
from __future__ import annotations

import pytest

from slidemage.version import release_key, zero_x_string


@pytest.mark.parametrize("text, expected", [
    ("v10.19.0", "v0.10.19.0"),
    ("v2.0.0", "v0.2.0.0"),
    ("10.17", "0.10.17"),
    ("V5.28.1", "V0.5.28.1"),
    ("v0.18.8", "v0.18.8"),
    ("v1.0.0", "v1.0.0"),
    ("v1.1.0-beta.2", "v1.1.0-beta.2"),
    ("", ""),
    ("unknown", "unknown"),
])
def test_zero_x_string(text, expected):
    assert zero_x_string(text) == expected


def test_the_rewritten_string_sorts_where_the_old_one_did():
    for old in ("v10.19.0", "v2.0.0", "v9.4.2"):
        assert release_key(zero_x_string(old)) == release_key(old)


def test_non_strings_are_left_alone():
    assert zero_x_string(None) is None
