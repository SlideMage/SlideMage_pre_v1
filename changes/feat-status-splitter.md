kind: new
reason: direct request: let the running renders list in the background previews window be made taller

The deck list and the list of running renders of the status window (background_previews.StatusDialog) sit in a vertical
QSplitter; the running list's fixed maximum height of 170 px is gone.

NEW: In the Background previews window you can drag the divider between the decks and the running renders.
- Drag the divider to show every render that is running; enlarging the window no longer gives all the room to the decks.
- The Background previews window remembers its size, place and divider position (per computer, not per project).
- In the Background previews window, every deck that is being rendered right now says "rendering", not only the first one.
- The Background previews window says when "Render now" is on (it ignores the idle rules for an hour) and how long it still lasts; the button then reads "End Render now" and puts the normal rules back.
