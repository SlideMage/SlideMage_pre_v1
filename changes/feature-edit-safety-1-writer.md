kind: fixed
reason: saves, version actions and Undo could overwrite a change made elsewhere, and a version that failed halfway left incomplete files

fileio.write_texts() is the one guarded writer for authored text: a process-wide lock around check, write and rollback, a write stamp, exclusive creation of new files (staged, then os.link; an exclusive open where the volume has no hard links), rollback in reverse that stops at the first file someone else changed, and PartialWriteError, which is also logged. deck_editor.apply(), slide saves and autosave, the first freeze, Patch, Overwrite, Restore, header regeneration, translation-link maintenance and image-reference rewrites go through it. The Source editor keeps the exact loaded or last-saved text; backups and freezes are built from it. deck_editor.DeckUndo is a (label, edits) entry of committed pairs; Undo checks every affected buffer and reverses the entry in one write. Removed slide_source.check_fresh, the copy2 backup and freeze paths, the plus-insensitive disk guard, restore_deck_text and the separate restore_final_flag write.

NEW: Saving, versions and Undo no longer overwrite changes made elsewhere.
- A save no longer overwrites a change another program made to the file a moment before; it reports the conflict.
- A version that fails halfway leaves complete files behind, never a half-written version.
- Undo of a deck edit refuses when the deck has changed since, instead of discarding that change.
