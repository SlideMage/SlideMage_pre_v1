# Design note: slide rename and delete that complete or change nothing (A4)

Status: **design, not started** (2026-11-24). From finding A4 of `docs/Code_Review_2026-11-24-v1.0.md`. Checked against
`develop` after #288 plus branch `fix/review-a3-a5-a8-a6` (A3 added a library check before anything changes).
The decisions for the user are in section 6.

## 1. The problem

The four id-slug changes and the delete in `slide_rename.py` are a chain of single writes. Each step is safe on its
own; the chain is not:

| Operation | Steps, in order today |
|---|---|
| `rename_slide_id` | move every `slides/<old>-*.tex` (git mv or plain), `ai_review.rename` after each move → rewrite deck calls (`rewrite_call_references`, one write per deck) → rewrite `\hyperlink{old}` in every slide → alt-text images update → alt-text slide notes update (a second write of the same file) → `library_data.update` → `slide_ids.append_slide_id` → `regenerate_headers` → `regenerate_translation_links` |
| `rename_slide_slug`, `set_slide_language`, `tag_untagged` (all `_apply_id_slug_rename`) | moves + `ai_review.rename` → deck call rewrites → headers → translation links |
| `delete_slide_id` | delete every file (git rm or unlink) → `ai_review.mark_reviewed` → remove deck calls → `alt_archive.archive_slides` → headers → translation links → `library_data.update` |

An exception at any step leaves the steps before it done, the rest not done, and no record of which. Typical causes:

- a Windows lock on one file (virus scanner, indexer, a sync client), which is the same `PermissionError` that
  `fileio.replace_with_retry` exists for;
- a deck that changed on disk meanwhile (`StaleFileError`);
- `git mv` refusing (an index lock left by another git process);
- a store that cannot be written. Since #288 and A3 an unreadable store raises before anything changes, but a write
  can still fail midway.

Concrete bad outcomes:

- **Rename:** files under the new id while the decks still call the old one, so every compile fails. Or the files
  moved but the new id is not in `slide_ids.csv`, so `mint_slide_id` can hand that id out again.
- **Delete:** files gone (unlink cannot be undone) while the decks still call them.
- **The UI:** `details_view._rename` catches only `FileNotFoundError`, `FileExistsError` and `ValueError`. A
  `PermissionError` or `StaleFileError` from the middle of a rename escapes to the global exception hook.

## 2. Goal

Every operation ends in one of exactly two states, and the caller can tell which:

1. **Done:** everything changed.
2. **Nothing changed:** everything that was changed is put back. When the undo itself fails, the error says exactly
   which files are in which state and which single action finishes the job.

Derived data that can always be rebuilt from the sources is not part of the transaction. That means the "Included in
decks" headers and the translation links (both regenerated from scratch), and the render store. A failure there is a
warning, never a rollback.

## 3. Design: plan first, then apply in order of reversibility

### 3.1 Plan (reads only)

A `SlideEdit` plan is built before anything is written:

- `moves: list[(src, dest)]`: all files, with the collision checks done now (they are done today too, but interleaved
  with the moves).
- `texts: dict[Path, (before, after)]`: every deck, fragment and topic block whose calls change (`rewrite_call_references`
  or `remove_call_references` on the exact text), plus every slide whose `\hyperlink{old}` changes. This is exactly the
  input `fileio.write_texts` takes.
- `stores: list[StoreChange]`: alt-text (images **and** slide notes in **one** update; this needs a new
  `alt_images.update_both()` that holds `_store_lock` once and writes once), `ai_review`, `library_data`, and for delete
  `alt_archive`. Each change is a mutation `old → new` that is idempotent, so applying it twice does no harm.
- `register: str | None`: the new id for `slide_ids.csv` (id rename only).
- `deletes: list[Path]` (delete only).

Checks done while planning:

- every store is strictly readable and writable: `alt_images.check_writable`, the archive, `library_data.check_writable`,
  and a strict `ai_review` read, which `ai_review` does not have yet;
- the destination names are free;
- the UI layer adds: no open editor tab holds unsaved edits of a file in `texts` or `moves` (section 4).

### 3.2 Apply

1. **Register the id** (`rename_slide_id`). It is never undone: an id left in the CSV is a reserved id nobody uses, which
   is harmless. Today this step runs last, so a failed rename leaves an unregistered id in use.
2. **Text edits** with `fileio.write_texts(plan.texts)`. It already checks every `before` first, writes each file
   whole, and puts the written ones back on failure. The calls still name the old id-slug at this point, so the
   order is chosen so that steps 2 and 3 are undone together.
3. **Moves**, recorded one by one. On a failure: move the recorded ones back in reverse (git mv back for tracked files),
   then undo step 2 (`write_texts` with `before` and `after` swapped). `ai_review.rename` moves out of this loop into
   the store step.
4. **Stores**, one update each. Before this step the sources are complete and consistent. A store failure here:
   **decision D1** (section 6).
5. **Derived data:** `regenerate_headers` and `regenerate_translation_links`. A failure is logged and shown as a warning
   ("Renamed; the deck headers could not be updated: … They are rebuilt the next time a deck is saved.").

**Delete** runs the same steps, with the file deletion last, after texts and stores. Because unlink cannot be undone,
the files are first moved into `.slidemage/trash/<timestamp>-<id>/` (git rm `--cached` plus a move for tracked files)
and removed only after every step succeeded. **Decision D2** asks whether to keep that folder as a recoverable trash.

### 3.3 Result and errors

- The functions return a `SlideEditResult` (what changed, warnings).
- On failure they raise `SlideEditError(OSError)`, whose message says "nothing was changed" or lists what is left
  and how to finish it.
- Every UI caller catches `(OSError, ValueError)`: `details_view._rename` and `_delete`, `panels/language.py`,
  `settings_languages.py` and the `cli.py` rename. Warnings go to the log and, for the GUI, a non-modal message.

## 4. Open editor tabs

`details_view._guard` refuses a rename or delete only while the **slide's own** file has unsaved edits. The decks that
step 2 rewrites are not checked, and neither path goes through `_guard`: `panels/language.py` (change the language)
and `settings_languages.py` (tag untagged slides).

An open deck tab with unsaved edits then holds stale text. Its next save either loses the rewrite or is refused as
stale. The plan's `texts` keys are exactly the files to check. Add a `window.unsaved_paths()` and refuse with the
existing `SAVE_FIRST` message when it intersects `texts` or `moves`.

## 5. Tests

These run in `tests/test_slide_edit_transactions.py`. Each builds a small project and snapshots every file's bytes,
then injects one failure per step:

- `move_file` fails at the 1st, 2nd and last move;
- `write_text_exact` fails on the 2nd deck;
- a deck changes between plan and apply;
- each store update fails;
- `regenerate_headers` raises.

After each failure the test asserts either "bytes identical to the snapshot" (except `slide_ids.csv`, which may have
the new id) or, for D1, the documented end state. Fake moves cover git-tracked files, plus one real `git` test where
git is available. The existing tests in `test_slide_ids.py` and `test_library_data.py` keep passing unchanged.

## 6. Decisions for the user

- **D1, a store fails after the files moved.** (a) Roll back everything: files, texts, the stores already done (each
  has an inverse `new → old`). (b) Keep the rename and warn, with a "Repair" action that re-runs the idempotent store
  changes. Recommended: **(a)** for the alt-text and library stores, which hold authored data; for `ai_review` (review
  marks) **(b)** is enough.
- **D2, delete trash.** (a) The trash folder is removed when the delete succeeds (only a safety net while it runs). (b)
  It is kept, `.slidemage/trash/` is pruned after 30 days, and Housekeeping lists it. Recommended: **(a)** for 1.0: git
  and the sync services already keep history, and (b) adds a UI.
- **D3, scope.** Recommended: all five operations in one change, since they share the plan and apply code. Or only
  `rename_slide_id` and `delete_slide_id` first, the two with stores.

## 7. Steps and size

1. `SlideEdit` plan and apply in a new `slide_edit.py`. `slide_rename` keeps its public functions as thin wrappers.
   Includes `alt_images.update_both` and a strict `ai_review` read. About 250–350 lines including docstrings.
2. Move the five operations onto it, one commit each, with their tests.
3. UI: catch `(OSError, ValueError)` everywhere and add the unsaved-tabs check of section 4.
4. Fragment (`kind: fixed`).

About 1–1.5 sessions at Opus/high. No project-format change, no compat entry.
