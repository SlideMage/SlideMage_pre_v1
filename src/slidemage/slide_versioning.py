# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""Per-slide version tracking (SlideMage's own freeze-then-bump workflow,
2026-08-20 direct instruction; since v8.18.0 with continuous saving).

Since v8.18.0 the Source view saves a slide as you type, and versions are
made on purpose, with "Update Version" (update_version()). The version line
then says what the content is: \\setSlideVersion{1-2-0} is version 1.2.0
itself, \\setSlideVersion{1-2-0+} (footer "v1.2.0+") has changed since
1.2.0. The first autosave after a version freezes it, if it is not frozen
yet (prepare_autosave()), so a version's content is always kept.

The tracked version itself lives inside current.tex as a
\\setSlideVersion{X-Y-Z} line (SlideMage_base.tex), the same
"tool-managed header line" pattern as the "%% Included in decks: ..."
line add_deck_headers.py maintains -- never hand-edited, always the
first thing this module's own set_marker()/strip_marker() touch on save.
A slide with no such line has simply never been through this workflow
yet; its footer omits the version segment entirely rather than showing
something wrong (\\ifSMSlideVersionSet, reset per-frame -- see that
file's own comments).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Literal, Optional

from .fileio import Edits, StaleFileError, read_text_exact
from . import slide_source
from .project import ProjectContext
from .slide_language import FROZEN_RE, frozen_name
from .tex_source import is_commented

Version = tuple[int, int, int]
BumpLevel = Literal["major", "minor", "patch"]

# The one baseline this module ever assumes on a slide's *first* tracked
# save: untracked content is treated as "already 1.0.0" -- the freeze
# captures it as exactly that, and the bump moves on from there (e.g. a
# first-ever "Minor" save freezes v1-0-0 and leaves current.tex at
# 1.1.0), matching how a slide.new()-minted slide's initial content has
# always informally been "version 1" even when nothing wrote that down.
DEFAULT_BASELINE: Version = (1, 0, 0)

# app_settings key (Settings -> General, off by default): leaving a slide that was edited and carries a
# "+" asks whether to make it a version now (CentreColumn._offer_version).
ASK_ON_LEAVE_SETTING_KEY = "ask_update_version_on_leave"
# app_settings key (Settings -> General, off by default): a deck compile typesets a slide that carries a "+" as it
# is now. Off, it typesets the slide's last version, the frozen file of the version on its "+" line
# (saved_version_lines).
RENDER_CHANGES_SETTING_KEY = "render_slide_changes_in_decks"
# app_settings key (Settings -> General, on by default): with RENDER_CHANGES_SETTING_KEY off, a deck compile that
# typesets some slides from their last version asks first (compile_actions._confirm_saved_versions, issue #97).
ASK_SAVED_VERSIONS_SETTING_KEY = "ask_before_compiling_last_versions"

_EMBEDDED_VERSION_RE = re.compile(r"\\setSlideVersion\{(\d+)-(\d+)-(\d+)(\+?)\}")
# Matches the whole tool-managed line, trailing newline included, so
# strip_marker() removes it cleanly rather than leaving a blank line
# behind. `%?` tolerates a trailing comment-continuation `%` some other
# tool-managed lines in this project use, even though set_marker() itself
# never writes one.
_MARKER_LINE_RE = re.compile(r"^\\setSlideVersion\{\d+-\d+-\d+\+?\}%?[ \t]*\r?\n?", re.MULTILINE)


def parse_marker(text: str) -> Optional[tuple[Version, bool]]:
    """(the version on the slide's version line, whether the content has
    changed since: a "+"), or None if it was never tracked (no
    \\setSlideVersion{} line yet)."""
    for match in _EMBEDDED_VERSION_RE.finditer(text):
        if not is_commented(text, match.start()):
            return (int(match.group(1)), int(match.group(2)), int(match.group(3))), bool(match.group(4))
    return None


def parse_version(text: str) -> Optional[Version]:
    """The version embedded in a slide's own current text, or None if it
    was never tracked (no \\setSlideVersion{} line yet)."""
    marker = parse_marker(text)
    return marker[0] if marker is not None else None


def version_text(text: str) -> Optional[str]:
    """The slide's version for display: "1.2.0", "1.2.0+" when it has changed
    since, None when untracked."""
    marker = parse_marker(text)
    return format_dot(marker[0]) + ("+" if marker[1] else "") if marker is not None else None


def format_hyphen(version: Version) -> str:
    """Filename-safe form, matching a version file's own "-vX-Y-Z.tex"
    suffix and \\slideversion{}'s own second argument."""
    return "-".join(str(part) for part in version)


def format_dot(version: Version) -> str:
    """Display form ("1.0.0") -- conventional semver, and what the
    compiled footer shows (SlideMage_base.tex's own
    \\setSlideVersion does this same hyphen-to-dot conversion at compile
    time; this is the Python-side equivalent for the save dialog)."""
    return ".".join(str(part) for part in version)


def version_label(version: str) -> str:
    """"v1.2.3" for a version in its file-name form ("1-2-3")."""
    return "v" + version.replace("-", ".")


def bump(version: Version, level: BumpLevel) -> Version:
    major, minor, patch = version
    if level == "major":
        return (major + 1, 0, 0)
    if level == "minor":
        return (major, minor + 1, 0)
    if level == "patch":
        return (major, minor, patch + 1)
    raise ValueError(f"unknown bump level: {level!r}")


def strip_marker(text: str) -> str:
    """Remove any existing \\setSlideVersion{} line -- called before
    re-inserting one (set_marker()) or when a save leaves the slide
    untracked, so a stray/stale marker from a previous save or a
    copy-pasted block never survives into the new content."""
    return _MARKER_LINE_RE.sub("", text)


def set_marker(text: str, version: Version, changed: bool = False) -> str:
    """Insert \\setSlideVersion{X-Y-Z} as its own line, right after
    whatever leading header-comment block the slide has (if any) and
    right before its first real content line -- the same "top of file"
    placement the "%% Included in decks: ..." header already uses.
    Always strips any existing marker first, so a re-save never
    accumulates duplicates regardless of where a previous one landed.
    `changed` writes the "+" (changed since `version`).
    """
    text = strip_marker(text)
    lines = text.splitlines(keepends=True)
    insert_at = 0
    for line in lines:
        if line.strip() == "" or line.lstrip().startswith("%"):
            insert_at += 1
        else:
            break
    lines.insert(insert_at, f"\\setSlideVersion{{{format_hyphen(version)}{'+' if changed else ''}}}\n")
    return "".join(lines)


def frozen_path(current_path: Path, id_slug: str, version: Version) -> Path:
    return current_path.parent / frozen_name(id_slug, format_hyphen(version))


def _base_file(current_path: Path, id_slug: str, text: str) -> tuple[Path, str | None]:
    base = parse_version(text) or DEFAULT_BASELINE
    path = frozen_path(current_path, id_slug, base)
    try:
        return path, read_text_exact(path)
    except FileNotFoundError:
        return path, None


def prepare_autosave(disk_text: str, new_text: str, frozen_text: str | None) -> tuple[str, bool]:
    """Return the editor text to save and whether the captured original needs a first freeze."""
    marker = parse_marker(disk_text)
    version = marker[0] if marker else DEFAULT_BASELINE
    freeze = frozen_text is None and (marker is None or not marker[1])
    changed = frozen_text is None or _changed_since(frozen_text, new_text)
    return set_marker(new_text, version, changed=changed), freeze


def autosave_text(path: Path, id_slug: str, disk_text: str, new_text: str) -> str:
    """The marked text a preview of the current editor buffer will render."""
    _, frozen = _base_file(path, id_slug, disk_text)
    return prepare_autosave(disk_text, new_text, frozen)[0]


def without_plus(text: str) -> str:
    """`text` with its version line's "+" taken off: for comparing a text an edit expects with
    the slide's, which may have got the "+" since (an autosave, an earlier edit)."""
    marker = parse_marker(text)
    return set_marker(text, marker[0]) if marker is not None and marker[1] else text


def carry_plus(current: str, new_text: str) -> str:
    """`new_text` with the "+" of `current`'s version line, if it has one and `new_text` names the
    same version: a write never takes the "+" off; only Update Version does."""
    marker, new_marker = parse_marker(current), parse_marker(new_text)
    if marker is not None and marker[1] and new_marker is not None and new_marker[0] == marker[0]:
        return set_marker(new_text, marker[0], changed=True)
    return new_text


def is_current_slide(path: Path) -> bool:
    from .slide_language import call_for_slide_path
    try:
        return call_for_slide_path(path)[0] == "slide"
    except ValueError:
        return False


def save_slide(ctx: ProjectContext, path: Path, new_text: str, eol: str, expected_text: str, *,
               backup: bool = True, mark: bool = True) -> tuple[str, Optional[Path], Optional[Path]]:
    """Save from an exact disk snapshot. Return editor text, backup path and first freeze."""
    new_text = new_text.replace("\r\n", "\n")
    edits: Edits = {}
    frozen = None
    if mark and is_current_slide(path):
        from .slide_language import call_for_slide_path
        base, base_text = _base_file(path, call_for_slide_path(path)[1], expected_text)
        new_text, freeze = prepare_autosave(expected_text, new_text, base_text)
        if freeze:
            frozen = base
            edits[base] = (None, expected_text)
        elif base_text is not None:
            edits[base] = (base_text, base_text)
    edits[path] = (expected_text, new_text.replace("\n", eol))
    backup_path = slide_source.commit_slide(ctx, path, edits, backup=backup)
    return new_text, backup_path, frozen


def mark_external_edit(ctx: ProjectContext, path: Path) -> bool:
    """A slide's current file that was changed outside the app (Claude Code in the terminal, another
    editor) has no "+": its content differs from its frozen version, and nothing here wrote it. Put the
    "+" on its version line now, so the footer and Update Version see it like an in-app edit. False when
    nothing was done (not a current slide, already marked, never frozen so nothing to compare with, or
    unchanged since its frozen version)."""
    from .slide_language import call_for_slide_path

    if not is_current_slide(path) or not path.is_file():
        return False
    raw = read_text_exact(path)
    text, eol = slide_source.editor_text(raw)
    marker = parse_marker(text)
    if marker is not None and marker[1]:
        return False
    version = marker[0] if marker is not None else DEFAULT_BASELINE
    id_slug = call_for_slide_path(path)[1]
    frozen, before = _base_file(path, id_slug, raw)
    if before is None or not _changed_since(before, text):
        return False
    after = set_marker(text, version, changed=True).replace("\n", eol)
    slide_source.commit_slide(ctx, path, {frozen: (before, before), path: (raw, after)}, backup=False)
    return True


def changed_slides(ctx: ProjectContext, deck, language: str) -> list[str]:
    """The id-slugs of the slides `deck` calls from their current file (not a pinned version) that
    carry a "+": changed since their last version, so what the deck compiles to is not a version
    any frozen file records. In the deck's order, each once."""
    from . import deck_language, slide_language

    found: dict[str, None] = {}
    for slot in deck_language.deck_slots(ctx, deck, language):
        call = slot.call
        if call.version is not None or call.id_slug in found:
            continue
        path = ctx.slides_dir / slide_language.current_name(call.id_slug)
        if not path.is_file():
            continue
        marker = parse_marker(slide_source.read_slide_source(path)[0])
        if marker is not None and marker[1]:
            found[call.id_slug] = None
    return list(found)


def saved_versions(ctx: ProjectContext, deck, language: str) -> dict[str, str]:
    """{id-slug: its last version's frozen file name} for each slide `deck` calls with a "+" (changed_slides) whose
    frozen file is there: what a deck compile typesets instead of the slide's current file while Settings → General
    does not compile the changes (saved_version_lines). A slide whose frozen file is missing keeps its current file."""
    from . import slide_language

    found = {}
    for slug in changed_slides(ctx, deck, language):
        marker = parse_marker(slide_source.read_slide_source(ctx.slides_dir / slide_language.current_name(slug))[0])
        if marker is None:
            continue
        frozen = slide_language.frozen_name(slug, format_hyphen(marker[0]))
        if (ctx.slides_dir / frozen).is_file():
            found[slug] = frozen
    return found


def saved_version_lines(ctx: ProjectContext, deck, language: str) -> list[str]:
    """The lines a deck compile's wrapper starts with so that each slide of saved_versions() is typeset from its
    last version's frozen file instead of its current file: LaTeX's file substitution
    (\\declare@file@substitution, LaTeX 2020-10), which \\slide{} and the other calls' \\input{slides/<id>-current.tex}
    then follow. Nothing in the framework or the deck changes. No lines when no slide qualifies."""
    from . import slide_language

    substitutions = [f"\\declare@file@substitution{{slides/{slide_language.current_name(slug)}}}{{slides/{frozen}}}"
                     for slug, frozen in saved_versions(ctx, deck, language).items()]
    return ["\\makeatletter", *substitutions, "\\makeatother"] if substitutions else []


def _content(text: str) -> str:
    """What a version is: the text without its header comments and version line."""
    from .slide_ids import body_of
    return strip_marker(body_of(text.replace("\r\n", "\n"))).strip()


def _changed_since(frozen_text: str, text: str) -> bool:
    """Whether the current `text` has content its frozen version does not. Taking out the
    \\SMFinalStateForStudents line that no deck needs any longer (reveal_steps.drop_dead_final_flag) is no
    change: the slide typesets as before. Adding the flag is one: students would see something else."""
    from .reveal_steps import remove_final_flag

    if _content(frozen_text) == _content(text):
        return False
    stripped = remove_final_flag(frozen_text)
    return not (stripped is not None and remove_final_flag(text) is None and _content(stripped) == _content(text))


def _updated_version(id_slug: str, raw: str, base_text: str | None, level: BumpLevel) -> tuple[Version, Version]:
    marker = parse_marker(raw)
    base = marker[0] if marker else DEFAULT_BASELINE
    if (marker and marker[1]) or (base_text is not None and _changed_since(base_text, raw)):
        return bump(base, level), base
    if base_text is None:
        return base, base
    raise ValueError(f"{id_slug} has not changed since v{format_dot(base)}.")


def plan_update(current_path: Path, id_slug: str, text: str, level: BumpLevel) -> tuple[Version, Version]:
    """Read-only version prediction for UI hints."""
    _, base_text = _base_file(current_path, id_slug, text)
    new, base = _updated_version(id_slug, text, base_text, level)
    if frozen_path(current_path, id_slug, new).exists():
        raise ValueError(f"v{format_dot(new)} of {id_slug} is frozen already, so the current content cannot be.")
    return new, base


def _marked_raw(raw: str, version: Version) -> str:
    text, eol = slide_source.editor_text(raw)
    marked = set_marker(text, version)
    return raw if marked == text else marked.replace("\n", eol)


def version_edits(current: Path, raw: str, frozen: Path, frozen_before: str | None, version: Version) -> Edits:
    """Patch and Overwrite publish identical frozen and current content."""
    after = _marked_raw(raw, version)
    return {frozen: (frozen_before, after), current: (raw, after)}


def update_version(ctx: ProjectContext, current_path: Path, id_slug: str, level: BumpLevel) -> tuple[Path, Version, Version]:
    raw = read_text_exact(current_path)
    base_path, base_text = _base_file(current_path, id_slug, raw)
    new, base = _updated_version(id_slug, raw, base_text, level)
    frozen = frozen_path(current_path, id_slug, new)
    if frozen.exists():
        raise ValueError(f"v{format_dot(new)} of {id_slug} is frozen already, so the current content cannot be.")
    edits = version_edits(current_path, raw, frozen, None, new)
    if base_text is not None:
        edits[base_path] = (base_text, base_text)
    try:
        slide_source.commit_slide(ctx, current_path, edits, backup=raw != edits[current_path][1])
    except OSError as exc:
        raise ValueError(str(exc)) from exc  # the current Patch dialog reports ValueError
    return frozen, new, base


def overwrite_version(ctx: ProjectContext, current_path: Path, id_slug: str) -> Version:
    raw = read_text_exact(current_path)
    frozen, before = _base_file(current_path, id_slug, raw)
    new, base = _updated_version(id_slug, raw, before, "patch")
    if new == base:
        raise ValueError(f"{id_slug} has not changed since v{format_dot(base)}.")
    edits = version_edits(current_path, raw, frozen, before, base)
    slide_source.commit_slide(ctx, current_path, edits, backup=raw != edits[current_path][1])
    return base


def revert_to_version(ctx: ProjectContext, current_path: Path, id_slug: str) -> Version:
    """Give the slide back the content of the version it was changed from (the version its "+" is on), keeping
    its own header and dropping the "+": the edits are elsewhere now (Update version → New slide, v8.58.0). No
    version number is used up, unlike restore_version(). Returns that version. Raises ValueError when the slide
    has no frozen version to go back to."""

    raw = read_text_exact(current_path)
    cur_text, eol = slide_source.editor_text(raw)
    new_text, base = reverted_text(current_path, id_slug, cur_text)
    if new_text != cur_text:
        slide_source.save_slide_source(ctx, current_path, new_text, eol, expected_text=raw)
    return base


def reverted_text(current_path: Path, id_slug: str, cur_text: str) -> tuple[str, Version]:
    """(`cur_text` given back the content of the version it was changed from, keeping its own header and
    without the "+", that version). Nothing is written: revert_to_version() writes it, the Source view puts it
    into the editor as one undoable edit. Raises ValueError when there is no frozen version to go back to."""
    _, old_raw = _base_file(current_path, id_slug, cur_text)
    base = parse_version(cur_text) or DEFAULT_BASELINE
    if old_raw is None:
        raise ValueError(f"{id_slug} has no frozen v{format_dot(base)} to go back to.")
    return _restore_content(cur_text, slide_source.editor_text(old_raw)[0], base), base


def _restore_content(current: str, old: str, version: Version) -> str:
    """Use the selected version's body and keep the current slide's deck header."""
    from .deck_headers import HEADER_RE

    restored = strip_marker(old)
    header = HEADER_RE.search(current)
    if header:
        restored = (HEADER_RE.sub(lambda _m: header.group(0), restored, count=1)
                    if HEADER_RE.search(restored) else header.group(0) + restored)
    return set_marker(restored, version)


class RestoreError(ValueError):
    """restore_version() cannot do it; the message says why."""


def restore_version(ctx: ProjectContext, current_path: Path, id_slug: str, version_path: Path) -> tuple[Optional[Path], Version]:
    """Make a frozen version's content the slide's current content (v5.22.0,
    direct instruction), archiving what is current now.

    1. The outgoing current.tex is frozen under its own tracked version
       (1.0.0 if it was never tracked), exactly as a Save would -- nothing is
       lost, and a deck can still pin it. Skipped (returns None) when that
       version file already holds the same content. Content that has
       changed since its version (a "+") is archived as the next patch
       version above every known one.
    2. current.tex gets the frozen file's content, keeping its own
       "%% Included in decks" header, and a new version: the highest version
       known (current or frozen) with the minor number bumped -- a version
       number is never reused, so the restored 1.0.0 content becomes e.g.
       1.2.0 while 1.1.0 stays archived.
    Returns (archived file or None, the new version). Raises RestoreError if
    the slide already has that content or the archive name is taken by
    different content."""
    raw = read_text_exact(current_path)
    old_raw = read_text_exact(version_path)
    known = [tuple(map(int, m.group(1).split("-"))) for p in current_path.parent.glob(f"{id_slug}-v*.tex")
             if (m := FROZEN_RE.search(p.name))]
    marker = parse_marker(raw)
    cur_version = marker[0] if marker else DEFAULT_BASELINE
    highest = max([cur_version, *known])
    archive_version = bump(highest, "patch") if marker and marker[1] else cur_version
    archive = frozen_path(current_path, id_slug, archive_version)
    try:
        existing = read_text_exact(archive)
    except FileNotFoundError:
        existing = None
    new = bump(max(highest, archive_version), "minor")
    edits = restore_edits(current_path, raw, version_path, old_raw, archive, existing, archive_version, new)
    try:
        slide_source.commit_slide(ctx, current_path, edits)
    except (OSError, StaleFileError) as exc:
        raise RestoreError(str(exc)) from exc
    return archive if existing is None else None, new


def restore_edits(current: Path, raw: str, selected: Path, old_raw: str, archive: Path,
                  existing: str | None, archive_version: Version, new: Version) -> Edits:
    cur_text, eol = slide_source.editor_text(raw)
    old_text, _ = slide_source.editor_text(old_raw)
    if strip_marker(cur_text).strip() == strip_marker(old_text).strip():
        raise RestoreError(f"{current.name} already has the content of {selected.name}.")
    if existing is not None and strip_marker(slide_source.editor_text(existing)[0]).strip() != strip_marker(cur_text).strip():
        raise RestoreError(f"{archive.name} already exists with different content, so the current "
                           "version cannot be archived under that name.")
    marker = parse_marker(raw)
    archived = _marked_raw(raw, archive_version) if marker and marker[1] else raw
    restored = _restore_content(cur_text, old_text, new).replace("\n", eol)
    return {archive: (existing, archived if existing is None else existing),
            selected: (old_raw, old_raw),
            current: (raw, restored)}
