kind: new
reason: direct request: show the colors' names in the theme form, and let the Color menu insert any color

The theme form's color cells (Palette, roles, optional colors) now show the name of the color next to the swatch, small and
grey: a palette cell its own name (c_primary_highlight, not only its label "Highlight"), a role or optional cell the
palette color its value comes to when the value is a hex that matches one (a name written in the field is not repeated).
The Color menu of the Source and split view ends in "Custom color…": it opens the color dialog (with its HTML field for a
typed hex) and wraps the selection in \textcolor[HTML]{RRGGBB}{...}, or leaves the cursor between the braces; a
cancelled dialog changes nothing. The literal color does not follow the theme or the color mode, and the static check has
no rule against it. Tests in test_theme_form_gui.py and test_source_view_gui.py.

NEW: The theme form shows each color's name beside its swatch, and the Color menu can insert any color.
- Palette colors show their c_ names, such as c_primary_highlight.
- Color, Custom color… asks for any color and inserts it as \textcolor[HTML]{RRGGBB}{...}.
