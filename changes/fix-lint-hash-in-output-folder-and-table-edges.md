kind: fixed
reason: direct request: the check before a build flagged the # of an output folder and the converted tables

The static check before a build called the "#" in `\deckoutputfolder{U:/#Work/...}` an error, although that path is never
typeset (the previous release allowed it in the settings, but not in the check). It also warned "SMTable rules will run
past the text" for tables whose column spec starts with `@{\hspace{..}}`, which is how the converted Word tables set
their edge by hand; it now accepts any `@{...}` at the start. Tests in test_latex_lint.py.

NEW: The check before a build no longer flags a "#" in an output folder path or tables with their own edge spacing.
- A deck with \deckoutputfolder{U:/#Work/Talks} builds without the "unescaped #" error.
- SMTable column specs starting with @{\hspace{..}} no longer get the "rules will run past the text" warning.
