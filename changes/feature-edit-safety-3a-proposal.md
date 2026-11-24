kind: new
reason: version actions saved your editor on their own and could write a slide or deck that had changed since the dialog was shown

CentreColumn.revise() runs every version action (Patch, Minor, Major, Overwrite, Save as new, Restore, Revert) from every surface (Preview, Source, Versions panel, the batch command, Compile's Update versions first) by path. It checks unsaved buffers without saving, captures a Qt-free slide_versioning.Proposal (edits, inputs including absent files, resolved occurrences with duplicates, the frozen inventory), shows the dialog, rechecks the capture and the write stamp after approval and commits one guarded write; clean buffers take the committed text in the same GUI turn. Patch, Overwrite, Restore, Revert and Save as new are pure transforms of captured text. Removed _written() and the implicit saves, slide_usage.apply_choices, apply_deck_versions, revert_to_version and slide_branch.Branched.

NEW: Version actions write exactly what you approved.
- Update version, Overwrite, Save as new, Revert and Make this the current version no longer save your editor for you: with unsaved edits they ask you to save first, so Cancel changes nothing.
- If a slide or deck changes while a version dialog is open, the action stops and offers to open the dialog again.
- Revert in the Preview acts on the selected slide and is undone with one Ctrl+Z.
