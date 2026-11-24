kind: new
reason: updating a slide used by several decks could switch decks you had not chosen and could change examples inside comments

Pinning and ID switching share one in-memory span splice over the captured executable occurrences, one change per physical offset (deck_editor.py, deck_language.py, slide_usage.py); calls in comments or verbatim stay byte-identical. Patch defaults to Leave calls as written and offers Keep only when its frozen file exists. Save as new has one checkbox per source path (slide_branch.py, ui/dialogs/new_slide_version.py), starts with the edited deck ticked and allows none. Its result offers one Undo switched calls entry for every switched file. Removed set_pin's write loop, name-keyed switch selection and the duplicate Keep entry.

NEW: Updating a slide used by several decks changes only what you chose.
- Update version leaves the decks' calls as they are unless you choose otherwise, and offers Keep only for a version that exists.
- Save as new switches only the files you tick, also when a deck and a block have the same name, and never changes examples inside comments or verbatim.
- After Save as new, Undo switched calls puts every switched deck back in one step.
