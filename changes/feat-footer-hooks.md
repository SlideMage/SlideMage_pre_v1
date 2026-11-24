kind: new
reason: direct request: the research theme's slide number should end on the border's right line and the footer sit closer to the bottom line

Two template hooks for the footer line: `\SMFooterRightEdge` (a distance from the page's right edge for the slide
number's right edge; empty keeps the old rule, the logo's padding edge, so no existing template changes) and
`\SMFooterTextRaise` (a length that raises the whole footer line from where the footer box centres it; 0 pt by
default). Both are in the theme form's footer section (theme_fields, theme_form_model, theme_file.MACRO_LENGTHS), the
stress and research test templates, and tests/test_research_hooks.py measures the first.

NEW: Themes can put the slide number on a page border and move the footer line closer to it.
- Two new footer settings for themes: where the slide number ends (measured from the page's right edge) and how far the footer line is raised.
