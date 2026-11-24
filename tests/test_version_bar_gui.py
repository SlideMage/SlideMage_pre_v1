# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""The Preview's version buttons: the version each makes, the signals, the hints."""

from slidemage.ui.kit.tokens import LIGHT
from slidemage.ui.workspace import version_bar
from slidemage.ui.workspace.version_bar import VersionBar, VersionState, bumped


def test_each_level_bumps_its_digit_and_resets_the_ones_after_it():
    assert bumped("1.2.3", "patch") == ("1.2.4", 2)
    assert bumped("1.2.3", "minor") == ("1.3.0", 1)
    assert bumped("1.2.3", "major") == ("2.0.0", 0)


def test_the_changed_digit_is_colored_with_the_arrow_after_it():
    html = version_bar.rich(["1", "3", "0"], 1, "#0000ff", "#111111")
    assert f'<span style="color:#0000ff">3{version_bar.ARROW}</span>' in html


def test_the_buttons_send_their_requests_and_carry_hints(qapp):
    bar = VersionBar(lambda: LIGHT)
    got = []
    bar.revert_requested.connect(lambda s: got.append(("revert", s)))
    bar.overwrite_requested.connect(lambda s: got.append(("overwrite", s)))
    bar.level_requested.connect(lambda s, level: got.append((level, s)))
    bar.new_slide_requested.connect(lambda s: got.append(("new", s)))
    bar.set_state(VersionState("aaa-EN-x", "1.2.3", True))
    buttons = bar._revert, bar._overwrite, *bar._levels.values(), bar._new
    for button in buttons:
        assert button.toolTip()
        button.click()
    assert got == [("revert", "aaa-EN-x"), ("overwrite", "aaa-EN-x"), ("patch", "aaa-EN-x"),
                   ("minor", "aaa-EN-x"), ("major", "aaa-EN-x"), ("new", "aaa-EN-x")]
    assert "v1.3.0" in bar._levels["minor"].toolTip()


def test_without_changes_the_buttons_are_off_and_say_why(qapp):
    bar = VersionBar(lambda: LIGHT)
    bar.set_state(VersionState("aaa-EN-x", "1.0.0", False, "No changes since v1.0.0."))
    assert not bar._overwrite.isEnabled() and bar._overwrite.toolTip() == "No changes since v1.0.0."
    bar.set_state(None)
    assert bar.isHidden()
