kind: fixed
reason: direct request: the theme form should save its changes by itself, as many users do not know Ctrl+S

A change made in the theme form went into the editor's buffer and was written by the file's autosave, which obeys the
AutoSave switch: with AutoSave off the form's edits stayed unsaved until Ctrl+S, and the form has no save button.
ThemeForm now emits `edited` after each change and SourceFile writes the file shortly afterwards (AUTOSAVE_DELAY_MS,
`write_now(force=True)`) whatever AutoSave says. Typing in the theme's source view still follows AutoSave. Test in
test_theme_form_gui.py.

NEW: Changes in the theme form are saved automatically, also with AutoSave off.
- The form has no save button; each change is written to the theme file a moment after you make it.
