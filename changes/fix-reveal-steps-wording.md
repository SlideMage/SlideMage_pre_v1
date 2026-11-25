kind: fixed
reason: direct request: Jürgen did not understand what the slide list's Visibility > Reveal steps… item does

The slide list's Call as item "Reveal steps…" is now "Only some reveal steps…" (slide_list.py VARIANT_TITLES and its tip), and its box opens with 1- (all steps) instead of 1, so choosing it no longer cuts a slide to its first step before the user typed anything. The box's title and text say what the list means (1- all, 1 only the first, 1,2, 2-, 1-2,4). The README and the message in deck_editor.step_edit_problem name the item by its new label. tests/test_slide_list_gui.py checks the default.

NEW: "Reveal steps…" in a slide's right-click menu is called "Only some reveal steps…" and no longer starts from the first step only.
- The box that asks which steps to show opens with all steps (1-) and explains what you can type.
