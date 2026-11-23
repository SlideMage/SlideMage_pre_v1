kind: new
reason: direct request: the footer words of the deck versions editable per deck, e.g. "speaker deck" for research talks

The footer's word for each deck version is a macro of latex/SlideMage_base.tex with the old text as its default
(\SMDeckLabelInstructor "instructor deck", \SMDeckLabelDuringCourse "student course deck", \SMDeckLabelAfterCourse
"student final deck", by \providecommand); \deckversion stores the macro, not its text, so a deck's own \def counts
wherever it stands. Deck settings (deck_settings.DECK_LABELS, read_settings, set_deck_label, apply_settings; the
General tab of the dialog) reads and writes a deck's \def\SMDeckLabel... lines: empty or the default writes none,
blanks are squeezed and LaTeX specials refused. Existing decks are unchanged; the version keys stay. docs/
SlideMageCommands.md and README.md say so. Test: test_deck_settings.py.

NEW: Each deck can choose the words its footer shows for the deck versions.
- In Deck settings, the instructor, during-course and after-course versions each get the footer word you type, for example "speaker deck" for a research talk; left empty, they keep "instructor deck", "student course deck" and "student final deck".
