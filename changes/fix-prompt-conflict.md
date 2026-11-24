kind: fixed
reason: direct request: blocking issue 3 of docs/FIX_BLOCKING.md

Translation prompt saves and override deletions in translation_prompts.py now use strict JsonStore.update()
operations that change only the selected entry and preserve unrelated prompts. Settings reuses its inline
save-error display and retains pending translation edits on failure. Regression tests in test_prompt_stores.py
and test_settings_gui.py cover conflicted-file preservation, unrelated entries, and retrying after repair.

NEW: Translation prompt changes preserve conflicted files.
- Saving a default or per-model translation prompt reports unreadable files and keeps the pending edit available.
- Changing one prompt preserves prompts for other models and language pairs.
