kind: new
reason: direct request: review item C3, the plugin API versioning policy for 1.0

Plugin API 1 is declared to be what SlideMage 1.0 ships. plugin_api.py loses the "added in v0.x / check with getattr"
notes (including the "Added in v10.12.2" one on TABLE_ENVIRONMENT) and gains a Versioning paragraph; docs/PLUGIN_GUIDE.md
has a new "Versioning" section (what is an addition, what is breaking, the "Since SlideMage 1.x." marker, how a too-old
SlideMage refuses a plugin) and README.md uses ">=1.0" in its plugin.toml example. No behaviour changes. New tests:
tests/test_plugin_api_versioning.py.

NEW: The plugin guide now says how the plugin interface changes after SlideMage 1.0.
- Plugin authors can rely on everything in the plugin interface when they require SlideMage 1.0 or newer.
