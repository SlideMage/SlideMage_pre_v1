# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""The project format guard (v4.1.0): <project>/.slidemage/project.json."""
from __future__ import annotations

import json

from slidemage import cli, project


def _info(root):
    return json.loads((root / project.PROJECT_INFO_PATH).read_text(encoding="utf-8"))


def _write(root, data):
    path = root / project.PROJECT_INFO_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_newer_format_asks_and_is_left_alone(tmp_path, monkeypatch):
    newer = {"format": project.PROJECT_FORMAT + 1, "last_app_version": "v5.0.0"}
    _write(tmp_path, newer)
    for answer in (False, True):
        def confirm(root, info):
            assert root == tmp_path and info == newer
            return answer

        monkeypatch.setattr(cli, "_confirm_newer_project", confirm)
        assert cli.check_project_format(tmp_path, "v4.1.0") is answer
        assert _info(tmp_path) == newer


def test_other_keys_stay_and_the_highest_version_never_goes_down(tmp_path):
    _write(tmp_path, {"format": project.PROJECT_FORMAT, "last_app_version": "v5.30.0",
                      "highest_app_version": "v5.30.0", "compat": {"dismissed": ["x"]},
                      "mine": 1})
    project.record_project_open(tmp_path, "v5.28.0")        # an older exe on a second PC
    data = _info(tmp_path)
    assert data["last_app_version"] == "v5.28.0" and data["highest_app_version"] == "v5.30.0"
    assert data["mine"] == 1 and data["compat"]["dismissed"] == ["x"]
    assert data["compat"]["checked_version"] == "v5.30.0"
