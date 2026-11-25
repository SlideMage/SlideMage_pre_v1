kind: new
reason: direct request: Rename slide… and Delete slide… in the Slide menu, around Remove from the deck

The Slide menu has "Rename slide…" before and "Delete slide…" after "Remove from the deck" (commands slide:rename and
slide:delete, also in the command palette). Both act on the one selected slide and open the dialogs of the Details view's
Rename… and Delete slide… buttons (DetailsPane.rename_slide / delete_slide take the slide's id-slug, so the Details view
need not be showing). Test in test_menu_bar_gui.py.

NEW: The Slide menu can rename a slide and delete it.
- Slide → Rename slide… and Slide → Delete slide… sit around Remove from the deck.
