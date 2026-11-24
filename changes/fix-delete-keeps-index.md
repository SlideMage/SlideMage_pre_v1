kind: fixed
reason: release blocker: a failed slide deletion staged the working copy in Git instead of restoring the staged revision

Preserve the original Git index records before deleting slides in slide_edit.py and restore them directly on
rollback instead of staging the working files. The transaction regression checks exact index records and working
bytes after library-write and move failures, including staged, unstaged and untracked slide files.

NEW:
- A failed slide deletion preserves exactly which edits you had staged in Git and leaves your working files intact.
