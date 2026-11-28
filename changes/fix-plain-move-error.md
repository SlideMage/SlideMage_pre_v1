kind: fixed
reason: found in the A4 click test: a rename that failed on a locked file showed the raw git command

A rename, delete or move of a slide that fails at one of its steps now says why in words a user can act on: `slide_edit.describe_failure` turns a failed `git mv` (whose error output `processes.move_file` now keeps) or a PermissionError into "the file is open in another program, or Windows did not allow the change (Git: renaming '...' failed: Permission denied)", and any other git refusal into "Git refused it (...)". Before, the message quoted the command line and its exit status ("Command ['git', 'mv', ...] returned non-zero exit status 128"). The rest of the message ("Nothing was changed." or the undo report) is unchanged. Tests: tests/test_slide_edit_transactions.py.

NEW: When renaming or deleting a slide fails because its file is open in another program, SlideMage now says so plainly.
- The message names the likely cause instead of quoting a Git command.
