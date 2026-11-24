kind: fixed
reason: direct request: findings B1, B4, C2 and C4 of the pre-1.0 code review

One JSON store (B1): fileio.JsonStore(path, version=, lock=, cache=, newer=, unreadable=) replaces the per-module
_read/_write code. read() is tolerant (the file's object, {} for a missing or damaged file) and may be served from an
mtime-stamped cache (app_settings' former cache, now fileio.clear_json_cache). update(change) reads the exact text
(strictly: a damaged file raises UnreadableFileError, or the store's own error through `unreadable`, and a file with a
newer "version" raises the `newer` error, so nothing is written), holds the lock, lets change(data) edit the object,
checks the file's text again right before the atomic replacement (expected_text) and, when another process wrote in
between, runs change again on the new text (3 attempts, then StaleFileError). strict=False reads a damaged file as empty,
for preferences. On-disk formats, file names and format versions are unchanged. Moved onto it: alt_images (update_store,
update_slide_notes, update_both, save_store: its lock is now an RLock, still one module-level lock around a whole
load-mutate-save, and now backed by expected_text, so a second window or a sync client writing the file in between is
noticed), alt_archive (every write goes through one _update), app_settings (project and machine files, with the
cache), compile_passes, draft_prompts, translation_prompts, qr_code, ai_review (cross-process lock plus expected_text),
ui/layout_settings, spelling/settings and the plugin settings in plugins/host.py. Left as it was: library_data (its
conflict-copy merge needs the text of several files and its own retry loop, and it already has the lock and
expected_text), package_sources (writes source.json inside a package folder with no read-modify-write beyond a
single record).

One rename and one swap (B4): latex_export._rename is gone (fileio.replace_with_retry). plugins.installer.swap_into_place
moved to fileio (installer re-exports it) and now renames through replace_with_retry; installer.install and
.remove, apply_pending's installs and removals, and packages.install and .remove use it, so every folder swap
retries a denied rename on Windows. updater has no folder swap of its own any more (install_zip already uses
replace_with_retry).

Run-time paths (C2): app_settings.MACHINE_STORE_PATH is app_settings.machine_store_path() and
ui/layout_settings.STORE_PATH is layout_settings.store_path(), both through project.config_dir() at call time. The
machine file is still ai_settings.json: renaming it would need a migration (a follow-up).

Small ones (C4): the atomic_write docstring no longer claims a line-ending conversion; the unused
alt_images.delete_entry is deleted. Tests: tests/test_json_store.py (JsonStore, the swap's rollback and retry, the
paths); the installer, packages, latex_export, conftest and layout/settings tests follow the renamed names.

NEW: Settings and descriptions are saved more safely.
- A second SlideMage window or a sync client that changes an image-description file while one is being saved is now noticed instead of silently overwritten.
- Installing or removing a plugin, theme or citation style retries a folder swap that Windows briefly denies instead of failing.
