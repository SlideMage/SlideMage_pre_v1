kind: new
reason: direct request: an \uncover entry in the Insert menu, under \only

The Insert menu of the Source and split view (latex_edit.INSERT_VISIBILITY_COMMANDS) now lists
`\uncover<2->{...}` right after `\only<2->{...}`. It wraps the selection like \only does; unlike \only the content keeps
its space before the step. Test in test_insert_popovers_gui.py.

NEW: The Insert menu has an \uncover entry under \only.
- \uncover<2->{...} wraps the selection so that it is invisible before step 2 but keeps its space.
