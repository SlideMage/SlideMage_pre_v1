kind: new
reason: direct request: a slide was not marked for review after Claude replaced its image file (a shell command in the terminal; the hook only saw Edit, Write and MultiEdit of slide text)

ai_review.media_snapshot() lists the project's image files (png, jpg, jpeg, pdf, eps; not dot-folders or the top-level pdf/) with modification time and size, and ai_review.mark_media_changes(before, source) marks the live slides that include an image added, replaced or removed since that snapshot (names as alt_blocks.referenced_images() reads them, with or without the suffix); a slide already marked keeps its kind. The plugin HookContext (plugins/hook.py, plugin_api.HookContext) offers both, so the Claude plugin's hook can take a snapshot before and after a Bash call; a plugin on an older SlideMage checks hasattr first. tests/test_ai_review.py, tests/test_plugin_host.py and the API snapshot tests/fixtures/plugin_api_1.json cover it.

NEW: A slide is marked for review when Claude Code changes one of its image files, not only when it edits the slide's text.
- Needs the Claude plugin release that watches Claude Code's shell commands.
