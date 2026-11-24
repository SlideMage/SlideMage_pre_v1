kind: fixed
reason: an edit could go to the wrong deck, lose unsaved changes, replace a version without asking or compile old versions after a failed update

The assistant's open_deck() resolves the open deck by path and refuses a deck name that matches more than one deck (ai/tools/slidemage.py). CentreColumn.save_as_new_slide() checks unsaved edits before it reads the slide; overwrite_version() asks first, naming the decks pinned to the version, and Cancel writes nothing; update_versions() returns False when any update failed, so Compile's "Update versions first" stops (ui/workspace/centre.py, compile_actions.py). Tests in test_agent_tools.py, test_slide_versions_gui.py and test_compile_flow_gui.py.

NEW: Four places where an edit could go to the wrong place or be lost are fixed.
- The assistant adds slides to the deck that is open, even when an archived deck has the same name.
- Save as new from the Preview no longer drops edits that were not saved yet.
- Overwrite asks before it replaces a version and names the decks that use it.
- Compile stops when updating the versions first fails, instead of compiling the old versions.
