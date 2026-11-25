kind: new
reason: direct request: Stefan asked whether the "+ Slide" and "+ Section" buttons under the slide list are used; Jürgen: remove them

The slide list no longer has the "+ Slide" and "+ Section" buttons below it (slide_list.py: add_bar, both buttons, and the helpers _add_slide and _end_point, which only they used). Slides and sections are added from the right-click menu of a slide or a section (before, after, at the start or end of a section), and the Add slide… command still adds a slide to a deck with none. tests/test_slide_list_gui.py adds sections through the section menu and calls add_slide() directly; README.md and docs/SlideMageCommands.md no longer name the buttons.

NEW: The slide list has more room: the "+ Slide" and "+ Section" buttons below it are gone.
- Add slides and sections from the right-click menu of a slide or a section, or with the Add slide… command.
