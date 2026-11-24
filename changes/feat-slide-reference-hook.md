kind: new
reason: issue #300: core read Exam Forge's private settings to check slide references

New plugin API call Host.add_slide_reference_check(check) and exception plugin_api.ReferenceCheckUnavailable (plugin_api.py, plugins/registry.py, plugins/host.py plugin_slide_references). slide_similarity._refuse_lost_links asks every loaded plugin on its worker thread before an exact copy is replaced: a returned line refuses with "<id> is still used: ...", and a check that cannot tell or raises refuses too. The Exam Forge-specific code is a marked fallback (TODO(C1)) that runs only while an exam-forge plugin without a check is loaded; the folder cache_dir()/plugins/exam-forge, which Exam Forge never used, is no longer searched. Settings.get is documented as safe on a worker. Tests: tests/test_plugin_slide_references.py, the API snapshot tests/fixtures/plugin_api_1.json.

NEW: Plugins can now tell SlideMage when a slide is still used in their data.
- Replacing a duplicate slide by its original is refused when a plugin (an exam bank, say) still refers to the duplicate, and the message names the plugin and the place.
- If a plugin cannot check (a bank folder is offline), the replacement is refused with the plugin's reason instead of going ahead.
