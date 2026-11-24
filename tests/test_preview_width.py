# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""The Preview's width does not depend on what it shows."""

from slidemage.ui.workspace import preview_view
from slidemage.ui.workspace.preview_view import TITLE_MAX, shortened


def test_a_long_title_is_cut_off_with_an_ellipsis():
    long = "Sustainable finance literacy predicts investment behavior beyond general financial literacy: " * 3
    cut = shortened(long)
    assert len(cut) == TITLE_MAX and cut.endswith("…")
    assert shortened("Main results") == "Main results"


def test_the_pane_asks_for_a_fixed_minimum_width(qapp):
    from PySide6.QtWidgets import QWidget
    from slidemage.ui.kit.tokens import LIGHT
    page = preview_view.PageView(lambda: LIGHT)
    assert page.minimumWidth() == preview_view.PAGE_MIN_WIDTH
