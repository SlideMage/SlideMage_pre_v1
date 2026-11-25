kind: fixed
reason: direct request: the preview still flickered a little while typing in the Source view

The first fix kept only the page held in the display cache. The render of the edited text (shown after the typing
pause) is a temporary page that the cache does not hold, so the next keystroke still swapped it for the Loading message.
The pane now remembers what its page was rendered from (`_shown_page`: slide, view, language, text hash) and keeps that
page, marked "Source changed", while a check is out and the text differs. Test in test_preview_queue.py.

NEW: Typing in the Source view no longer makes the preview flicker at the second and later keystrokes either.
- The preview keeps showing the latest page, marked "Source changed", until the next one is ready.
