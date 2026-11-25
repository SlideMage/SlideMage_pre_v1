kind: fixed
reason: direct request: an output folder such as U:/#CurrentWork/... could not be set because of the "#"

The deck settings refused a "#" in an output folder or file path. LaTeX never sees it: \deckoutputfolder discards its
argument unexpanded and SlideMage reads the path from the deck text. Only { } and % (a comment) can break the line, so
only those are refused now. Test in test_deck_settings.py.

NEW: Output folders for a deck may contain a "#" in their path.
- A path such as U:/#CurrentWork/Presentations can now be set in the deck settings.
