kind: new
reason: the version dialogs did not say what each deck would show afterwards, and Overwrite did not list the decks pinned to the version

A pure function in slide_usage.py reads each captured call's outcome off the proposal: follows the edited current slide, keeps vX (unchanged), keeps vX: content replaced, or switches to new slide Y. The version dialogs show it per call and update it as choices change; blocks and literal \input fragments list the courses they affect; two conditional hints cover translations and saved-version compiles. Overwrite's confirmation is the usage dialog in read-only mode. Tests in test_slide_usage.py and test_slide_versions_gui.py.

NEW: The version dialogs say what each deck will show.
- Every deck that uses the slide gets a line: follows the edited slide, keeps a version, keeps a version whose content is replaced, or switches to the new slide.
- Overwrite lists every deck pinned to the version before you confirm.
