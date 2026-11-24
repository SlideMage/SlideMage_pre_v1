kind: new
reason: direct request: consolidate the uncommitted work of 2026-11-24 - Preview version buttons, Help > Check for updates for extensions, two fixes

Preview: new ui/workspace/version_bar.py: the version buttons (Revert, Overwrite, Patch, Minor, Major, Save as new) at
the top right of the Preview in the Split and Preview views, each showing the version it makes with the bumped digit
marked. The Source view computes the state (VersionState) and the pane shows it; for a slide not open in the Source
view, centre computes it from the file on disk. The pane's minimum width no longer follows its content (a long title is
elided, chips and notices shorten), a page rounded to whole pixels keeps the 16:9 size, and a slide reopened at a picked
step no longer flashes its final page first. Tests: test_version_bar_gui.py, test_preview_width.py.

Help > Check for updates also checks the installed themes, citation formats and plugins at once, whatever the update
mode (an update mode of off offers what it finds, never installs it), and says when they are up to date
(maintenance.check_extension_updates; `manual` on the three done handlers). Tests: test_plugin_updates.py,
test_theme_sources_gui.py, test_manual_citation_updates.py.

A line break (\, \*, \[2mm]) in a frame title is a space in the slide list instead of dropping the next word
(alt_blocks.clean_frame_title, test_titleframe_keys.py). The background previews row says "Preview rendering module
starting…" until the first count of stored previews arrives.

NEW: Version buttons in the Preview, and Check for updates covers your extensions.
- The Preview shows Revert, Overwrite and Patch / Minor / Major buttons at the top right, each with the version it makes.
- The Preview keeps its width when a slide with a long title or notice is shown.
- Help → Check for updates also looks for updates of your themes, citation formats and plugins, and says when they are up to date.
- A line break in a slide's title shows as a space in the slide list.
