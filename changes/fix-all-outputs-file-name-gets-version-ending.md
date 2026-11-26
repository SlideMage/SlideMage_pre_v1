kind: fixed
reason: direct request: a file name in Deck settings, All outputs, left every version with the same name

A file name (with an extension) declared for all outputs was used literally for every output, so compiling several
versions together made them collide and SlideMage fell back to its own default names, dropping the typed name.
compiler.resolve_output_location now gives such a name each job's ending (what follows the deck's name in the default
file name): Handout.pdf becomes Handout-instructor.pdf, Handout-after-course.pdf, Handout-instructor-presenter.pdf, with
a chapter, language or colour mode where those apply. A name given for one version, the presenter PDF or the transcript
stays as typed. The transcript takes the same ending for a name given for all outputs (version-aware decks), and its
extension is ignored since it writes .md and .html.

The PDF Output tab now has a Folder and a File name field per output (the deck file still holds one \deckoutputfolder
path per output, so existing decks read as before). The name needs no extension; one typed (.pdf, .md, .html) is
dropped. deck_settings.split_output and join_output convert between the two; a path left untouched keeps its text byte
for byte; a name without a folder goes to the folder for all outputs, else to pdf/ (transcripts/ for the transcript).
Tests in test_compile_mode.py, test_deck_settings.py and test_deck_settings_gui.py.

NEW: Deck settings, PDF Output now has a folder and a file name per output, and a name for all outputs gets each version's ending.
- Type the file name with or without its extension.
- Handout becomes Handout-instructor.pdf and Handout-after-course.pdf; the transcript's .md and .html follow the same naming.
