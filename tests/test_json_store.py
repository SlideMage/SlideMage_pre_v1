# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""fileio.JsonStore (one JSON store for every per-feature file) and fileio.swap_into_place, and the settings paths
that follow the config folder."""
import json
import os
import threading
import time

import pytest

from slidemage import app_settings, fileio, project
from slidemage.fileio import JsonStore, NewerFormatError, StaleFileError, UnreadableFileError
from slidemage.ui import layout_settings


def test_read_is_tolerant(tmp_path):
    store = JsonStore(tmp_path / "s.json")
    assert store.read() == {}
    for contents in (b"{broken", b"\xff", b"[]", b"null"):
        store.path.write_bytes(contents)
        assert store.read() == {}


def test_update_creates_the_file_in_the_stores_format(tmp_path):
    store = JsonStore(tmp_path / "sub" / "s.json", sort_keys=False)
    assert store.update(lambda data: data.update({"b": 1, "a": "é"}))
    assert store.path.read_text(encoding="utf-8") == '{\n  "b": 1,\n  "a": "é"\n}\n'
    assert not store.update(lambda data: False)


@pytest.mark.parametrize("contents", [b"{broken", b"\xff", b"[]"])
def test_a_strict_update_refuses_a_damaged_file_and_leaves_it(tmp_path, contents):
    store = JsonStore(tmp_path / "s.json")
    store.path.write_bytes(contents)
    with pytest.raises(UnreadableFileError):
        store.update(lambda data: data.update(x=1))
    assert store.path.read_bytes() == contents
    store.update(lambda data: data.update(x=1), strict=False)       # preferences: the new value wins
    assert json.loads(store.path.read_text()) == {"x": 1}


def test_the_stores_own_error_types_are_raised(tmp_path):
    class Damaged(Exception):
        pass

    class Newer(Exception):
        pass

    store = JsonStore(tmp_path / "s.json", version=2, newer=Newer, unreadable=lambda _error: Damaged())
    store.path.write_text("{", encoding="utf-8")
    with pytest.raises(Damaged):
        store.update(lambda data: None)
    store.path.write_text('{"version": 3}', encoding="utf-8")
    with pytest.raises(Newer):
        store.update(lambda data: None)
    with pytest.raises(NewerFormatError):
        JsonStore(store.path, version=2).read_strict()
    assert JsonStore(store.path, version=2).read() == {"version": 3}        # a newer file may still be read
    store.path.write_text('{"version": 2}', encoding="utf-8")
    assert store.update(lambda data: data.update(x=1))


def test_expected_text_catches_a_write_between_read_and_replace(tmp_path):
    store = JsonStore(tmp_path / "s.json")
    store.update(lambda data: data.update(a=1))
    runs = []

    def change(data):
        runs.append(dict(data))
        if len(runs) == 1:                      # another process writes after this one has read
            store.path.write_text('{"a": 1, "other": true}\n', encoding="utf-8")
        data["b"] = 2

    assert store.update(change)
    assert runs == [{"a": 1}, {"a": 1, "other": True}]      # run again on what the other process wrote
    assert json.loads(store.path.read_text()) == {"a": 1, "b": 2, "other": True}


def test_expected_text_conflict_is_raised_when_attempts_run_out(tmp_path):
    store = JsonStore(tmp_path / "s.json")
    store.update(lambda data: data.update(a=1))
    counter = iter(range(100))

    def change(data):
        store.path.write_text(json.dumps({"n": next(counter)}), encoding="utf-8")
        data["b"] = 2

    with pytest.raises(StaleFileError):
        store.update(change, attempts=2)
    assert "b" not in json.loads(store.path.read_text())


def test_the_lock_is_held_around_an_update_and_a_factory_works(tmp_path):
    lock = threading.Lock()
    store = JsonStore(tmp_path / "s.json", lock=lock)
    seen = []
    store.update(lambda data: seen.append(lock.locked()))
    entered = []

    class Guard:
        def __enter__(self):
            entered.append(True)

        def __exit__(self, *_):
            entered.append(False)

    JsonStore(tmp_path / "t.json", lock=lambda: Guard()).update(lambda data: None)
    assert seen == [True] and entered == [True, False]


def test_after_runs_once_the_file_is_written(tmp_path):
    store = JsonStore(tmp_path / "s.json")
    order = []
    store.update(lambda data: order.append("change"), after=lambda data: order.append(store.path.exists()))
    assert order == ["change", True]
    store.update(lambda data: False, after=lambda data: order.append("not called"))
    assert order == ["change", True]


def test_the_cache_is_dropped_when_the_files_mtime_changes(tmp_path):
    path = tmp_path / "s.json"
    store = JsonStore(path, cache=True)
    path.write_text('{"a": 1}', encoding="utf-8")
    old = time.time() - 60                      # older than the 2 s that the cache does not trust
    os.utime(path, (old, old))
    assert store.read() == {"a": 1}
    path.write_text('{"a": 2}', encoding="utf-8")      # same size, other content: only the mtime tells
    os.utime(path, (old + 5, old + 5))
    assert store.read() == {"a": 2}
    first = store.read()
    first["a"] = 99
    assert store.read() == {"a": 2}                       # the caller got a copy
    path.write_text('{"a": 3}', encoding="utf-8")
    os.utime(path, (old + 5, old + 5))                   # unchanged stamp: still the cached one
    assert store.read() == {"a": 2}
    fileio.clear_json_cache()
    assert store.read() == {"a": 3}
    path.unlink()
    assert store.read() == {}


def test_a_write_through_the_store_forgets_the_cached_file(tmp_path):
    path = tmp_path / "s.json"
    store = JsonStore(path, cache=True)
    store.write({"a": 1})
    os.utime(path, (time.time() - 60,) * 2)
    assert store.read() == {"a": 1}
    store.update(lambda data: data.update(a=2))
    assert store.read() == {"a": 2}


# -- the shared folder swap

def test_swap_puts_the_folder_in_place_and_keeps_nothing_behind(tmp_path):
    staging, final, old = tmp_path / "staging", tmp_path / "final", tmp_path / ".old" / "backup"
    staging.mkdir()
    final.mkdir()
    (staging / "new").write_text("new")
    (final / "original").write_text("old")
    fileio.swap_into_place(staging, final, old)
    assert (final / "new").read_text() == "new"
    assert (old / "original").read_text() == "old" and not staging.exists()


def test_swap_rolls_back_when_publishing_fails_and_retries_a_denied_rename(tmp_path, monkeypatch):
    staging, final, old = tmp_path / "staging", tmp_path / "final", tmp_path / ".old" / "backup"
    staging.mkdir()
    final.mkdir()
    (staging / "new").write_text("new")
    (final / "original").write_text("old")
    real, calls, denied = os.replace, [], []
    monkeypatch.setattr(fileio.time, "sleep", lambda _seconds: None)

    def replace(source, target):
        calls.append((source, target))
        if (source, target) == (final, old) and not denied:
            denied.append(True)
            raise PermissionError("held by a virus scanner")      # retried
        if source == staging:
            raise OSError("cannot publish")
        real(source, target)

    monkeypatch.setattr(os, "replace", replace)
    with pytest.raises(OSError, match="cannot publish"):
        fileio.swap_into_place(staging, final, old)
    assert calls == [(final, old), (final, old), (staging, final), (old, final)]
    assert (final / "original").read_text() == "old" and not old.exists()
    assert (staging / "new").read_text() == "new"


# -- settings paths are computed when asked

def test_settings_paths_follow_a_config_folder_set_after_import(tmp_path, monkeypatch):
    monkeypatch.undo()          # the autouse fixtures point both at a temporary file: undo them for this test
    monkeypatch.setattr(project, "config_dir", lambda: tmp_path / "config")
    assert app_settings.machine_store_path() == tmp_path / "config" / "ai_settings.json"
    assert layout_settings.store_path() == tmp_path / "config" / "layout.json"
    layout_settings.set("k", 1)
    assert layout_settings.get("k") == 1 and (tmp_path / "config" / "layout.json").is_file()
