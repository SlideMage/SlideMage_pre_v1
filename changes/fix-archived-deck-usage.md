kind: fixed
reason: direct request: an archived deck was still listed in the preview status window

Archiving a deck dropped its stored previews and its usage row, but the window then selected the archived deck again,
and the deck-opened, slide-focused and view/language handlers of background_previews wrote a new usage row for it
(touch_deck creates a missing row). Those handlers now skip archived decks.

NEW: An archived deck leaves no trace in background previews.
- After archiving a deck, its previews are removed, it is no longer rendered, and viewing it does not bring it back into the preview bookkeeping.
