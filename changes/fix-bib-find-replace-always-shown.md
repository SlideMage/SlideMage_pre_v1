kind: new
reason: direct request: the .bib edit view always shows the search and replace bars

The Source view's find bar (Find, Replace, Replace All) starts hidden and Esc or its close button hides it. For the
bibliography file (SlideMage.bib) it is now always shown (`FindBar(permanent=True)` from SourceFile): no close button, and
Esc in an entry only gives the focus back to the editor. Slides and decks keep the hidden bar that Ctrl+F / Ctrl+H open.
Test in test_find_replace_gui.py.

NEW: The bibliography's edit view always shows the find and replace bars.
- Search and replace in the .bib is there as soon as you open it; Slide and deck sources still open it with Ctrl+F or Ctrl+H.
