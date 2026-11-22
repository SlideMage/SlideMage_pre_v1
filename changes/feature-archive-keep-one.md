kind: new
reason: direct request: in the comparison, buttons to choose which version to keep in the archive, or to leave without doing anything

The comparison page of "Archive unused content" (ui/dialogs/housekeeping.py, DIFF_PAGE) has three buttons: "Keep the
archived copy", "Keep the one from slides/" (or media/) and "Change nothing", which goes back to the review as Back
did. Keeping one calls the new unused_content.settle_archived_copy(): the other copy goes to the Recycle Bin
(deck_snapshot.move_to_trash(); when that fails nothing changes and the page says so). Keeping the file archives it as
usual; keeping the archived copy treats the file as archived (review marks and image descriptions,
unused_content._after_archiving(), split out of archive_files()). The file's row leaves the review, the other ticks
stay, and the list page counts again on the way back. Tests: tests/test_archive_existing_copies.py,
tests/test_housekeeping_gui.py.

NEW:
- Archive unused content: when a file and its archived copy differ, the comparison lets you keep either one in the
  archive (the other goes to the Recycle Bin) or change nothing.
