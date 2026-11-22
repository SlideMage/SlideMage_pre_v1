# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""Archiving a file whose name archive/ holds already: identical copies are removed from their folder, an archived
text that differs only in SM names and comments is replaced, anything else is left where it is and said so."""
from __future__ import annotations

from slidemage import unused_content

OLD = "\\begin{gothamtable}[gap=12pt]{lll}\nrow\n\\end{gothamtable}\n"
NEW = "\\begin{SMTable}[gap=12pt]{lll}\nrow\n\\end{SMTable}\n"


def put(folder, name: str, text: str):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_bytes(text.encode("utf-8"))
    return path


def test_the_state_of_the_copy_in_archive_tells_the_three_cases_apart(ctx):
    archive = ctx.slides_dir / "archive"
    source = put(ctx.slides_dir, "a-EN-X-v1-0-0.tex", NEW)
    assert unused_content.archive_copy_state(source, archive) is None
    put(archive, source.name, NEW)
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_SAME
    put(archive, source.name, OLD)
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_OLDER
    put(archive, source.name, "%% Included in decks: old-deck\n" + NEW)           # only a comment differs
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_OLDER
    put(archive, source.name, NEW.replace("row", "row % a note"))                  # a trailing comment, not code
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_OLDER
    put(archive, source.name, NEW.replace("row", "row \\par"))                     # code differs
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_DIFFERS
    put(archive, source.name, OLD + "an edit of its own\n")
    assert unused_content.archive_copy_state(source, archive) == unused_content.COPY_DIFFERS


def test_archiving_over_existing_copies_never_loses_a_differing_one(ctx):
    archive = ctx.slides_dir / "archive"
    same = put(ctx.slides_dir, "s1-EN-X-v1-0-0.tex", NEW)
    older = put(ctx.slides_dir, "s2-EN-X-v1-0-0.tex", NEW)
    differs = put(ctx.slides_dir, "s3-EN-X-v1-0-0.tex", NEW)
    fresh = put(ctx.slides_dir, "s4-EN-X-v1-0-0.tex", NEW)
    put(archive, same.name, NEW)
    put(archive, older.name, OLD)
    put(archive, differs.name, OLD + "an edit of its own\n")
    log: list[str] = []
    moved = unused_content.archive_files(ctx, [], [same, older, differs, fresh], log.append)
    assert moved == (0, 3)                                           # the differing one is not counted
    assert not same.exists() and not older.exists() and not fresh.exists()
    assert (archive / older.name).read_text(encoding="utf-8") == NEW   # the older archived text was replaced
    assert differs.read_text(encoding="utf-8") == NEW                  # left where it is ...
    assert (archive / differs.name).read_text(encoding="utf-8").endswith("an edit of its own\n")   # ... archive untouched
    assert any("Left s3-EN-X-v1-0-0.tex where it is" in line for line in log)
    assert any("identical copy" in line for line in log) and any("replaced the older copy" in line for line in log)


def test_media_with_an_identical_copy_is_removed_and_a_different_one_stays(ctx):
    archive = ctx.media_dir / "archive"
    same = put(ctx.media_dir, "a.png", "one")
    other = put(ctx.media_dir, "b.png", "one")
    put(archive, "a.png", "one")
    put(archive, "b.png", "another")
    assert unused_content.archive_files(ctx, [same, other], [], lambda _line: None) == (1, 0)
    assert not same.exists() and other.read_text() == "one" and (archive / "b.png").read_text() == "another"


def bin_of(tmp_path):
    """A stand-in for the Recycle Bin: the trashed files land in tmp_path/bin, numbered."""
    folder = tmp_path / "bin"
    folder.mkdir()

    def trash(path):
        path.replace(folder / f"{len(list(folder.iterdir()))}-{path.name}")
        return True
    return folder, trash


def test_keeping_the_file_archives_it_and_trashes_the_archived_copy(ctx, tmp_path):
    archive = ctx.slides_dir / "archive"
    path = put(ctx.slides_dir, "a-EN-X-v1-0-0.tex", NEW)
    put(archive, path.name, OLD + "an edit of its own\n")
    folder, trash = bin_of(tmp_path)
    log: list[str] = []
    assert unused_content.settle_archived_copy(ctx, path, unused_content.KEEP_FILE, log.append, trash) is None
    assert not path.exists() and (archive / path.name).read_text(encoding="utf-8") == NEW
    assert [p.read_text(encoding="utf-8") for p in folder.iterdir()] == [OLD + "an edit of its own\n"]
    assert any("Archived slide: a-EN-X-v1-0-0.tex" in line for line in log)


def test_keeping_the_archived_copy_trashes_the_file(ctx, tmp_path):
    archive = ctx.media_dir / "archive"
    path = put(ctx.media_dir, "a.png", "new picture")
    put(archive, path.name, "old picture")
    folder, trash = bin_of(tmp_path)
    log: list[str] = []
    assert unused_content.settle_archived_copy(ctx, path, unused_content.KEEP_ARCHIVED, log.append, trash) is None
    assert not path.exists() and (archive / path.name).read_text(encoding="utf-8") == "old picture"
    assert [p.read_text(encoding="utf-8") for p in folder.iterdir()] == ["new picture"]
    assert any("Kept the archived copy of a.png" in line for line in log)


def test_nothing_changes_when_the_recycle_bin_refuses(ctx):
    archive = ctx.slides_dir / "archive"
    path = put(ctx.slides_dir, "a-EN-X-v1-0-0.tex", NEW)
    put(archive, path.name, OLD)
    for keep in (unused_content.KEEP_FILE, unused_content.KEEP_ARCHIVED):
        problem = unused_content.settle_archived_copy(ctx, path, keep, lambda _line: None, lambda _path: False)
        assert problem.startswith("Couldn't move slides/") and problem.endswith("nothing was changed")
        assert path.read_text(encoding="utf-8") == NEW and (archive / path.name).read_text(encoding="utf-8") == OLD
