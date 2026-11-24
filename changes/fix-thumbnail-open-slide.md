kind: fixed
reason: direct request: the active slide had no thumbnail in the slide list

Since the menu rework (v0.17.40) SourceView.buffer() returns the buffer's text, not a (text, selection) pair, but
slide_list._thumbnail_source still took its first item: the first character of the text. Every slide open in the Source
view was looked up with that one character, never matched its stored render, and showed no thumbnail. It passes the
whole text on again.

NEW: Slides open in the Source view show their thumbnail in the slide list again.
- The slide you are working on no longer loses its thumbnail in the slide list.
- A slide that can only be rendered inside its deck (an agenda or contents slide) now says so when you hover over its empty thumbnail, and what to do: compile the deck once.
