kind: new
reason: direct request: a screen color picker; and four smaller requests (footer language in lower case, no black status pill in dark mode, the review check does not switch the slide, fewer questions on Overwrite)

Tools → Pick color from screen… (Source and Split views; ui/workspace/color_picker.py, source_view.py): the screen under the pointer is photographed and shown frozen with a magnifier and the hex value; a click copies "#RRGGBB" to the clipboard (Esc or a right click cancels, the arrow keys move one pixel). The footer's language code is lower case ("v1.0.0en") in the framework (SlideMage_base.tex, \SMSlideLanguageFooterTag), so every theme follows. The muted status chips of the Preview and of the background previews are plain text, not a black pill, in dark mode (kit_qss.py, a "plain" property). A click on the "Not reviewed" check button in the slide list reviews the slide without selecting or focusing it (slide_tree.py). Overwrite asks only when another deck, a pinned call or a translation is affected, as the version buttons already did; slide_versioning.capture gathers the usage for "overwrite" too, which a direct Overwrite did not before. Tests: test_color_picker.py, test_ai_review_gui.py, test_slide_versions_gui.py.

NEW: A colour picker in the Tools menu, and a few smaller polish fixes.
- Tools → Pick color from screen… lets you click any pixel on the screen; its hex colour is copied to the clipboard.
- The footer shows the language in lower case, for example "v1.0.0en".
- Status text under the preview no longer sits on a black pill in dark mode.
- Clicking the "Not reviewed" check in the slide list marks the slide reviewed without switching to it.
- Overwrite no longer asks for confirmation when no other deck, pinned call or translation is involved.
