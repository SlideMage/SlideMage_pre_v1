kind: new
reason: direct request: Update version's dropdown should offer the patch, minor and major bumps directly

The caret menu of the Update version split button (source_view._set_revert_menu) lists "Update as patch · vX.Y.Z",
"Update as minor · ..." and "Update as major · ..." (greyed out when there is nothing to freeze) below "Revert to
vX.Y.Z…"; a pick emits version_level_requested, which centre.update_version_as turns into freeze_version() at that
level without the question about the level. Also: the status line below the preview keeps its height, so the slide
no longer jumps when a notice appears or goes.

NEW: Update version has a dropdown with Patch, Minor and Major.
- The arrow next to "Update version" now also offers to update as a patch, minor or major version directly, with the new version number shown.
- The preview no longer jumps when a slide has a notice such as "Previous render" and the next one has none.
