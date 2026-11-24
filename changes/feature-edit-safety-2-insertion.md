kind: fixed
reason: a failure while adding a slide to a deck could leave a second copy of the slide behind, and Import and Add block could not be undone

Shared, captured ID drawing, CSV appending and deck splicing (slide_ids.py, deck_editor.py, slide_add.py) replace per-route code. Plugin insertion and the assistant's create_slide commit slides, deck and registry in one write; the Add sheet, add_slide and task-bubble translation keep a registered slide and retry insertion only, against the original deck path. Failures after a commit are reported as committed. A translation backlink in an unsaved source buffer is one guarded editor patch after the disk writes. Import splices the deck and appends the CSV once and publishes media exclusively; import and Add-block record exact Undo. Bibliography, topic-block metadata, bundled CSV merging, new decks and assistant file writes use the guarded writer. Removed the plugin's CSV snapshot-and-restore loop and the assistant's manual rollback tree.

NEW: Adding and importing slides is safer when something fails.
- If adding a slide to a deck fails, the new slide stays in the library and adding it again only inserts it, without a second copy.
- A failure after the slide was added is reported as a warning, not as "not added".
- Import and Add block can be undone again; Undo removes the deck calls and keeps the slides in the library.
