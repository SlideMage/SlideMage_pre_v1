kind: fixed
reason: direct request: the preview image flickered at every keystroke in the Source view in Split view

After an edit the preview dropped the slide's page for a "Loading…" message while the check of the edited text was out,
and showed it again afterwards, at every pause between keystrokes. While a check is out, the page already on show for the
slide, view and language now stays on the screen marked "Source changed" (preview_view._show_selected_page); the message
still appears when another slide is shown or there is no page to keep. Test in test_preview_queue.py.

NEW: Typing in the Source view no longer makes the preview flicker.
- The preview keeps showing the slide, marked "Source changed", while it catches up with what you type.
