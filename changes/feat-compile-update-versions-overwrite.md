kind: new
reason: direct request: the version dialog of Compile's "Update versions first" had no Overwrite

The dialog that asks how significant the changes of several slides are (Update versions first before a compile, Update
version of all changed slides) offered Major, Minor and Patch only. It now has Overwrite too: each slide replaces the
frozen version it is based on, as Overwrite does for a single slide, instead of becoming a new version.
slide_versioning.batch_edits takes the level "overwrite". Test in test_restore_version.py.

NEW: The version dialog for several changed slides now has an Overwrite button.
- Overwrite replaces the version each changed slide is based on, instead of freezing a new one.
