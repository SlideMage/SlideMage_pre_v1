kind: fixed
reason: direct request: the Update Version question came after the next slide was already shown

Leaving an edited slide in the slide list asked about Update Version only after the focus had moved. State.set_focused_slide
now calls a `leave_check` just before another slide takes the focus; the centre writes the slide's pending edits and asks
then, so the old slide stays on show until the answer and the new one appears after it. The Update Version itself still
runs right after the switch (the list is mid-selection). Opening a file, switching decks, rescans and closing tabs or the
window keep asking afterwards, as before. Test in test_centre_gui.py.

NEW: The question about a new slide version comes before the next slide is shown.
- When you move away from a slide you changed, SlideMage asks about a new version first and then shows the next slide.
