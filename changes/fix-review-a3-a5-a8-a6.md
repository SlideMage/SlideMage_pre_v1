kind: fixed
reason: direct request: fix A3, A5, A6 and A8 of docs/Code_Review_2026-11-24-v1.0.md, the pre-1.0 code review

A3: library_data read library.json and its sync conflict copies with json.loads and indexed entries without a check,
so one file that was not valid JSON (a merge conflict, a copy cut off by a sync) broke the Library page, Add slide and
unused-content detection, and stopped a slide rename or delete after files had already moved. A conflict copy that
cannot be read is now left out with a warning and kept on disk (only copies that were merged are retired); entries of
the wrong shape are left out; a damaged library.json reads as empty for display and makes update() raise
fileio.UnreadableFileError without writing. slide_rename.rename_slide_id and delete_slide_id call
library_data.check_writable() before changing anything; Delete slide shows the error.

A5: processes.is_git_tracked raised FileNotFoundError when the project has a .git folder but git is not on PATH, so
every slide rename, delete and archive failed there. It now answers False (plain move or unlink) when git cannot run
or takes longer than 30 s; git mv and git rm have the same timeout.

A8: the user's .bib was written in place and converted from CRLF to LF, and adding an entry wrote it twice. It is now
written with write_text_exact in its own line endings, once. The agent's write_file, sm_rename, slide_import, new
theme templates, compile_passes.json and package source files are written through fileio (complete or not at all);
sm_rename refuses a file that changed while it ran.

A6: "Stop this job" (CancelToken.stop_current) killed the process tree, but run_streamed let go of a process whose
pipe a missed helper kept open only after "Stop all" (2026-11-19): a single-job stop could hang the run. The token now
remembers the processes stop_current killed, and run_streamed gives them the same grace time.

Also removes two unused imports (slide_versioning, ui/workspace/maintenance). Tests: tests/test_review_fixes.py.

NEW: Damaged library files, a missing git and a stuck stop no longer break slide work.
- The Library page, Add slide and archiving keep working when the library file or one of its sync conflict copies is damaged; a damaged file is never overwritten.
- Renaming, deleting and archiving slides works on a computer where the project is a git checkout but git is not installed.
- A .bib file keeps its line endings when SlideMage sorts it or adds an entry.
- Stopping a single compile job no longer hangs when a TeX helper process survives the stop.
