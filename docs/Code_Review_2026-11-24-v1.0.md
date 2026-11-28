# Code review before v1.0 (2026-11-24)

`develop` @ 73fd1506 (v0.17.42): 361 Python files, about 98,700 lines under `src/slidemage/`. The review looked for
inefficiencies, duplicated mechanisms, inconsistencies and error-prone code. Method: ruff with a wide rule set, a
search for helpers defined in more than one module, a scan for unreferenced code, then reading the hotspots. Earlier
reviews were not repeated: the plugins review of 2026-10-28, the preview-rendering findings and
`CODE_REVIEW_PLAN.md`.

Not covered: the LaTeX/Lua side, `ui/kit/` (QSS and widgets), the internals of `transcript.py` and the test suite.
No tests were run. The working tree held an uncommitted change to `ui/workspace/background_previews.py` that was not
made in this review. It was left untouched.

Every finding below gives file:line. **Verified** means it was reproduced on a scratch project or with the regexes
themselves; the rest come from reading the code.

**Status (2026-11-24):** A1 and A2 fixed (SlideMage/SlideMage#288). A3, A5, A6 and A8 fixed on branch
`fix/review-a3-a5-a8-a6`, together with the two unused imports C4 mentions. A4 and A7 have design notes waiting for
decisions: `docs/plans/rename-delete-transactions.md` (D1-D3) and `docs/plans/update-install-safety.md` (U1, U2).
B6 fixed (one cache root per project, `project.project_cache_dir`).
C3 done (plugin API policy at 1.0, `docs/PLUGIN_GUIDE.md` "Versioning").
C1 done (#300): plugins answer through `add_slide_reference_check`; a marked Exam Forge fallback stays until its new release is out.
D2 fixed (`ui/polling.py`: polling timers pause while minimized, run slower on battery).
Open: A4, A7 (after the decisions), A9, B (except B6), C, D (except D2).

## Summary: what to do before 1.0

| # | Finding | Kind | Effort |
|---|---|---|---|
| A1 | Saving a slide summary deletes every image description when `alt-text.json` cannot be parsed (**verified**) | data loss | S |
| A2 | Delete and rename of a slide miss calls the deck parser recognizes, including SlideMage's own `\SMReview{\slide{…}}` (**verified**) | broken decks | S–M |
| A3 | A malformed `library.json` breaks the Library page and Add slide, and aborts rename and delete halfway | crash, half-done edits | S |
| A4 | Slide rename and delete are not transactional | half-done edits | M |
| A5 | `move_file`/`delete_file` crash when `.git` exists but `git` is not on PATH | crash | XS |
| A6 | "Stop this job" can hang the way the 2026-11-19 fix solved only for "Stop all" | hang | S |
| A7 | The flat update install has no rollback, and app updates are not checked against a hash | broken install | S–M |
| A8 | User files written directly, not through `fileio` (`.bib`, AI `write_file`, `sm_rename`, …) | torn writes, line endings | S |
| B1 | Ten JSON stores, each with its own read/write and its own guarantees | duplication behind A1, A3, A8 | M |
| B2 | Leftover HTTP provider code in core: a third copy, used only by a test | dead code, about 220 lines | XS |
| B3 | About 15 raw `threading.Thread` + signal patterns and 4 QThread subclasses beside `run_in_background` | duplication, silent thread deaths | M |
| B4 | Rename-with-retry written twice; installs swap folders without it | duplication, Windows failures | S |
| B5 | Slide-call parsing outside `deck_editor` (the cause of A2) | duplication | S |
| C1 | Core reads the Exam Forge plugin's private files | layering | S |
| C3 | Plugin API is "version 1" but grows by "added in v0.x, use getattr" | API policy at 1.0 | decision |

Suggested order: A1 together with B1's strict read; A2 together with B5; then A3, A5, A8 and A6. A4 and A7 need a
short design note first. B2 is a quick deletion. B3, B4 and the C items can go into 1.0.x. D1 and D2 should wait
until after 1.0.

---

## A. Bugs and risks

### A1. Image descriptions lost when `alt-text.json` cannot be parsed (verified)

`alt_images._read_raw()` uses `fileio.read_json()`, which returns `{}` for a file that is not valid JSON
(`alt_images.py:457`, `fileio.py:131`). `_save_slide_notes()` builds on that dict and writes it back
(`alt_images.py:535-550`). So when the file is unreadable, a slide-summary save writes a store that has only
`version` and `slides`. **Every image entry is gone.**

Reproduced on a scratch project: an `alt-text.json` with git conflict markers, then one
`update_slide_notes()` call. `load_store()` raises `JSONDecodeError`, but the slide-notes path does not. The result
is `{"version": 3, "slides": {"abc": …}}`.

Causes in practice include a git merge conflict, a Nextcloud or Dropbox partial sync, or a disk-full truncation.
The same read-tolerantly-then-write pattern is in:

- `alt_archive._read()` (`alt_archive.py:67`), the archive that promises "nothing is dropped";
- `translation_prompts`, `draft_prompts`, `qr_code` (`_store_path` + `read_json`);
- `app_settings._read()`.

**Fix:** two kinds of read. Tolerant `read_json()` is for display only. Every read-modify-write path uses a strict
read: on bad JSON it raises, and it may move the file aside as `alt-text.corrupt-<time>.json` before telling the user.
This belongs in the shared store of B1.

### A2. Delete and rename leave calls behind (verified)

`slide_rename` has three regexes of its own instead of the call positions that `deck_editor.parse_slide_calls()`
already returns:

- `_line_removal_pattern()`, used by `delete_slide_id()` (`slide_rename.py:473-499`);
- `_reference_pattern()`, used by `set_slide_language()` and `rename_slide_slug()` (`slide_rename.py:63-70`);
- the pattern inside `rename_slide_id()` (`slide_rename.py:400-404`).

Checked against `deck_editor.SLIDE_CALL_RE`:

| Deck line | Parser sees the call | Delete removes it |
|---|---|---|
| `\SMReview{\slide{abc-Foo}}` (SlideMage writes this itself, `deck_editor.py:557`) | yes | **no** |
| `\SMReview[check]{\slide{abc-Foo}}` | yes | **no** |
| `\slide {abc-Foo}` | yes | **no** |
| `\conditionalslide [instructor]{abc-Foo}` | yes | **no** |
| `  \slide{abc-Foo} % note` | yes | yes |

Rename misses the same whitespace forms. In every case the deck keeps a call to a file that no longer exists, so
the next compile fails. **Fix:** parse each deck with `parse_slide_calls()` and edit by `call_start`/`call_end`.
To remove a line, use `line_start`/`line_end`, or `outer_start`/`outer_end` for a review-wrapped call. Then delete
the three regexes. This is B5.

### A3. A malformed `library.json` breaks several features

`library_data._read()` calls `json.loads()` and indexes `entry["ids"]` with no guard (`library_data.py:55-65`). It
reads the main file and every Nextcloud conflict copy. One copy that is not valid JSON, or not a dict, raises in:

- the Library page (`ui/pages/library/page.py:172`), Add slide (`ui/dialogs/add_slide.py:380`) and unused-content
  detection (`unused_content.py:130`);
- `rename_slide_id()` (`slide_rename.py:448`) and `delete_slide_id()` (`slide_rename.py:560`). Both call it **after**
  slide files were moved or deleted and the decks rewritten, so the operation stops halfway (A4).

**Fix:** a conflict copy that cannot be parsed is skipped with a log line. A main file that cannot be parsed is
handled the A1 way. Pre-check the store before the first file moves.

### A4. Rename and delete are not transactional

`rename_slide_id()` runs these steps in order: move files, rewrite decks, rewrite `\hyperlink`s, update the
alt-text images, update the alt-text slide notes (a second write of the same file), update the library, register
the new id in `slide_ids.csv`, regenerate headers and links (`slide_rename.py:350-454`). `delete_slide_id()` and
`_apply_id_slug_rename()` are built the same way.

An exception at any step (A3, A5, a Windows file lock) leaves a half-renamed project. The new id is registered last,
so a failed rename leaves files under an id that `slide_ids.csv` does not reserve.

**Fix:** register the id first and check every store before the first move. Then do the text edits as one
`fileio.write_texts()` batch, which already rolls back on failure (`fileio.py:93-128`). If a later step fails, say
which steps were done instead of raising.

### A5. Git helpers crash without `git`

`processes.is_git_tracked()` runs `git` with no `OSError` handling and no timeout (`processes.py:20-28`).
`move_file()` and `delete_file()` call it whenever `<root>/.git` exists. On a machine where the project is a git
checkout but `git` is not on PATH, every slide rename, delete and archive raises `FileNotFoundError`. This happens
with GitHub Desktop only, or on a second PC that syncs the folder. **Fix:** on `OSError` or a timeout, fall back to
the plain move or unlink, and log it.

### A6. "Stop this job" can hang

`run_streamed()` lets go of a process whose pipe stays open only when `cancel.is_set()` (`compiler.py:496-505`). This
was the 2026-11-19 fix for a MiKTeX helper that survived the kill. `CancelToken.stop_current()`, behind a row's stop
button (`compile_controller.py:175`), kills the tree but sets only `_job_killed`, not the event
(`compiler.py:402-412`). When that kill misses a helper, the read loop waits forever and the run hangs until the user
also presses "Stop all". **Fix:** keep a set of processes stopped by `stop_current()` and start the grace timer for
them too.

### A7. Update install: no rollback, no hash check

- `updater.install_zip()` (the flat, non-folder build) replaces files one at a time (`updater.py:396-411`). A failure
  in the middle, such as a virus scanner holding a DLL, leaves a mix of old and new files. The `.old` copy is kept only
  for the executable. Stage every file first, then swap, and undo the swaps already made on failure. The folder build
  already works this way.
- Downloads are checked by TLS and the zip CRC only (`updater.py:355-377`). Plugins (`expected_sha256`) and themes
  (`.sha256` files) are checked by hash; the app itself, the most privileged download, is not. GitHub's release API
  reports a `digest` for each asset; compare it after the download.
- `Path(member.filename).name` flattens the zip without a check that two entries share a name (`updater.py:396`).

### A8. User files written outside `fileio`

`fileio` says every store and record is written beside its target and renamed into place. These write directly:

| Where | What | Extra issue |
|---|---|---|
| `bibliography.py:58`, `:297` | the user's `.bib` | read with universal newlines and written with `\n`, so a CRLF file is converted; `add_entry()` writes the file twice (append, then `sort_entries()`) |
| `ai/tools/edits.py:171` | the agent's `write_file` | |
| `sm_rename.py:251` | slide sources during a macro rename | |
| `compile_passes.py:55` | settings store | the only JSON store not using `write_json` |
| `slide_import.py:528`, `themes.py:318`, `package_sources.py:160`, `plugins/upgrade.py:118,144`, `updater.py:195` | new files and markers | |

The `.bib` case matters most: the file is the user's and is often shared through git. Use `read_text_exact`,
`write_text_exact` and `write_json`.

### A9. Smaller ones

- `presenter_window.py:281`: a `return` inside `finally` swallows any exception from `present_pdf_file()` when an
  update is waiting (ruff B012).
- `compiler.py:329-333`: an exception in a compile listener is dropped without a log line. Most of the other
  `except Exception` blocks in core log or explain themselves; this one should log too.
- Three readers of `<pdf>.inputs.json` (`batch_render.py:72`, `preview_cli.py:66`, `preview_requests.py:372`) omit
  `encoding=`. This is harmless today because `json.dumps` escapes non-ASCII characters, but it is one helper's job in
  `deck_context`, which writes the file (`deck_context.py:316`).

---

## B. Duplicated mechanisms to merge

### B1. One JSON store instead of ten

Each feature has its own `_store_path`/`_read`/`_write`: `alt_images`, `alt_archive`, `app_settings`,
`compile_passes`, `draft_prompts`, `translation_prompts`, `qr_code`, `library_data`, `package_sources` and the plugin
settings. Their guarantees differ:

| Guarantee | Has it |
|---|---|
| format version + `NewerStoreError` | `alt_images`, `alt_archive` |
| cross-process lock + `expected_text` + conflict-copy merge | `library_data` only |
| in-process `threading.Lock` only | `alt_images`. Its comment says "never across processes", but a second window, SlideMage Presenter, a Claude Code hook or a second PC syncing the folder are all other processes |
| mtime cache | `app_settings` |
| atomic write | all except `compile_passes` |
| strict read for read-modify-write | none (A1) |

A small `fileio.JsonStore(path, *, version=None, lock=None)` with `read()` (tolerant), `update(fn)` (strict read,
lock, `expected_text`, atomic write) and an optional cache would remove the per-module copies. It would also fix A1,
A3 and the `compile_passes` part of A8 in one place. `library_data.update()` already has the right shape to copy.

### B2. HTTP provider code left in core

`ai/providers.py:127-345` (`_HttpProvider`, `_shutdown_socket`, `_error_detail`, `_image_media_type`) stayed behind
when the providers moved to plugins (d73614cf). Nothing in `src/` uses it. Only `tests/test_ai_providers.py` does.
Both plugins carry their own copy: `slidemage-plugin-claude/claude/api/_http.py` and
`slidemage-plugin-ollama/ollama/http.py`. Delete it from core along with its test. If a shared transport is wanted,
offer it once through `plugin_api` and have both plugins import it.

### B3. Background work: one helper, many hand-made threads

`ui/background.run_in_background()` handles cancellation, parent lifetime, busy reasons and the logging of an
exception that `done()` raises. Code that bypasses it:

- **Raw threads plus a signal:** `maintenance.py` (11 sites, e.g. `:103`, `:408`, `:746`, `:823`, `:928`, `:950`,
  `:1038`), `window.py:859`, `theme_sample_view.py:236`, `:515`, `terminal/sync.py:103`, `image_preview.py:61`,
  `presenter_window.py:32`, `ai/tools/previews.py:43`. Several catch only one exception type. For example,
  `startup_update_check` catches only `UpdateError` (`maintenance.py:399-406`). Any other error ends the thread
  silently and the result signal never comes. They also repeat the `except RuntimeError: pass  # window gone`
  workaround that `Handle` replaces.
- **Own `QThread` subclasses:** `ai/chat.py:141`, `compile_controller.py:37`, `palette.py:134`.

Move the one-shot cases to `run_in_background`. Keep the long-lived workers (the compile controller, the step queue)
as they are.

### B4. Rename with retry, and folder swaps

- `latex_export._rename()` (`latex_export.py:233`) is a copy of `fileio.replace_with_retry()`.
- The folder swaps in `plugins/installer.py` (`swap_into_place()` at `:217`, plus two inline copies at `:303` and
  `:334`), `packages.py:228` and `updater.py:408` use bare `os.replace`. `fileio` itself documents that a
  freshly written folder on Windows needs the retry, and an install is exactly that case. Use one
  `swap_into_place()` in `fileio`, built on `replace_with_retry`.

### B5. Slide-call parsing outside `deck_editor`

Besides `deck_editor.SLIDE_CALL_RE` and `parse_slide_calls()`, there are the three `slide_rename` regexes (A2),
`latex_edit._DECK_CALL_RE` (`latex_edit.py:103`) and the macro list in `prose_spans.py:92`. The same pinned↔live
mapping is defined twice: `slide_usage.PINNED` (`slide_usage.py:37`) and `deck_language.PARTNER_MACROS`
(`deck_language.py:28`). Keep one macro table in `deck_editor` and import it everywhere.

### B6. Three cache folders per project (fixed 2026-11-24)

Now `cache_dir()/projects/<id>/` with `page-images/`, `previews/` and `render-store/`; the old folders are moved there
once (`project.migrate_cache_root`), and `RenderStore` no longer deletes `render-results` on every start.

Each project has `cache_dir()/preview-cache/<id>/` (page images), `cache_dir()/previews/<id>/` (TikZ, PDF render
cache, `preview-maintenance.lock`) and `cache_dir()/render-store/<id>/`. `RenderStore.__init__` still deletes the old
`preview-cache/<id>/render-results` every time it starts (`render_store.py:81`). One root per project with subfolders
would make housekeeping and any "clear cache" action one `rmtree`. This can wait until after 1.0, with a migration.

---

## C. Inconsistencies

### C1. Core reads a plugin's private files

`slide_similarity.py:127-140` opens `config_dir()/plugins/settings/exam-forge.json` and
`cache_dir()/plugins/exam-forge` by path to check bank folders. Core should not know one plugin's storage layout. A
plugin hook would avoid it, for example "does your data reference slide id X?", contributed through the registrar
like `add_render_priority`.

### C2. Names and import-time paths

- The machine-wide settings file of the now AI-free core is still `ai_settings.json` (`app_settings.py:48`).
- `MACHINE_STORE_PATH` and `ui/layout_settings.STORE_PATH` are computed at import time, so a config-folder override
  set later (tests, portable mode) does not reach them. Use functions, as `project.config_dir()` callers do elsewhere.

### C3. Plugin API versioning at 1.0

`API_VERSION = 1` (`plugin_api.py:78`), yet about 25 docstrings say "added in v0.13.21 / v0.14.36, check with
getattr". One still names the old scheme: "Added in v10.12.2" (`plugin_api.py:90`). For 1.0, declare that API 1 is
what 1.0 ships, drop the getattr advice for anything already in it, and bump the API version (or a minor API
version) from then on. This is a decision to make, not a code fix.

### C4. Small ones

- The `fileio.atomic_write()` docstring says text is written "with plain \n line ends", but the function does not
  convert. Callers rely on it keeping theirs (`fileio.py:53`).
- `alt_images.delete_entry()` is dead: its docstring says nothing calls it, and no test does (`alt_images.py:504`).
- Lint: `pyproject.toml` selects only fatal rules. A wider run finds 52 unused `noqa` comments (RUF100) and a mix of
  `Optional[X]` and `X | None` at `target-version = py311`. Adding `B012`, `PLW1510`, `SIM115`, `RUF100` and `B904`
  would cost nothing to keep clean. The `B023` hits were all false positives here (closures called inside the loop).

---

## D. Efficiency and complexity (after 1.0)

### D1. `PreviewPane` is a god-class

`ui/workspace/preview_view.py:425` onwards holds:

- about 60 state fields;
- six caches (`_prefetched`, `_compressed`, `DisplayCache`, `_step_pages`, `_step_pixmap`/`_step_image`, `_adhoc`);
- two thread pools, a `StepRenderQueue` and a `RenderService`;
- five timers, including a permanent 5 s poll. While visible, the poll re-reads and hashes the source on the GUI thread
  (`_image`, `:692`).

Most past preview bugs (flicker, "Counting…", stale steps) came from state invalidation in this class. Moving the
lookup and cache model into a Qt-free object would make it testable without widgets. This is a refactor for after
1.0, not before.

### D2. Polling

Timers poll at 200 ms and 1 s (`ai_route`), 400 ms (`assistant_header`, "neither has a signal"), 1 s
(`background_previews`, `terminal/sync`), 5 s (preview) and 60 s (access check). Each is cheap, but together they
keep a laptop on battery awake. `power_status` exists, but none of these polls check it. Consider stopping polls while
the window is minimized, and adding signals where "neither has a signal" can be fixed.

### D3. Minor

- `alt_images.save_store()` parses the whole store again (`_read_raw_for_save`) right after `load_store()` parsed it,
  for every single-entry edit. B1 would remove this.
- `bibliography.add_entry()` writes the file, then `sort_entries()` reads and writes it again (A8).

---

## Not code, noticed in passing

Old worktrees are still on disk: `.claude/worktrees/boxed-final`, `.claude/worktrees/rework-menus` and
`D:\Dropbox\repos\SlideMage-wt`. They make repository-wide searches return duplicate hits.
