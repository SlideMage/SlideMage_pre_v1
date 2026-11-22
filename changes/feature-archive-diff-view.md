kind: new
reason: direct request: add a diff view to the Archive unused content dialog

Housekeeping, "Archive unused content": a file whose name slides/archive/ or media/archive/ already holds with other
content (unused_content.COPY_DIFFERS) is listed unticked and stays where it is. The review page now has "Compare with
the archived copy", enabled for such a row (a double click on it does the same). It opens a third page of the sheet
(ui/dialogs/housekeeping.py, DIFF_PAGE) with the lines of the archived copy against the file
(ui/workspace/chat/format.diff_rows(), three lines of context, styled like the chat's diff cards); for files that are
not UTF-8 text it gives the two sizes. "Back" returns to the review with its ticks kept. Tests:
tests/test_housekeeping_gui.py.

NEW:
- Archive unused content: for a file that stays because a different file of the same name is already archived,
  "Compare with the archived copy" shows what differs between the two.
