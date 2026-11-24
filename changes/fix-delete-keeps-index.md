kind: fixed
reason: direct request: blocking issue 2 of docs/FIX_BLOCKING.md

Preserve the original Git index records before deleting slides in slide_edit.py and restore them directly on
rollback instead of staging the working files. The transaction regression checks exact index records and working
bytes after library-write and move failures, including staged, unstaged and untracked slide files.

NEW:
- A failed slide deletion preserves exactly which edits you had staged in Git and leaves your working files intact.
