kind: new
reason: direct request: a way to put an edited GitHub theme back to its online version

Settings → Plugins has no way to undo edits of a theme: "Check for update" only offers newer versions. A theme row of a
theme from GitHub now has "Revert to online version": after asking, it installs the newest eligible release again over
the installed theme (the same download and checks as an update, also when the version is the same) and moves the
project's copy of the theme (the template, its layout profile and its scheme folder, as "Copy to my project and edit"
makes them; themes.project_copies) to the Recycle Bin, so the decks follow the online version. Tests in
test_theme_sources_gui.py.

NEW: Themes from GitHub can be reverted to their online version in Settings, Plugins.
- "Revert to online version" installs the release again and sends the project's edited copy of the theme to the Recycle Bin.
