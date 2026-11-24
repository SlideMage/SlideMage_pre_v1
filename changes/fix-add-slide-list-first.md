kind: fixed
reason: direct request: Add slide → Existing showed no slides for a minute in a project with a thousand slides

The Add slide sheet read the previews of all slides before it filled the list, so the list stayed empty (and the search
found nothing) until the last preview was read, with no message. It now fills the list as soon as the slides, groups
and blocks are read, shows "Loading the project's slides…" until then, and adds the previews one by one afterwards.
Closing the sheet stops the preview job. Test in test_add_slide_gui.py.

NEW: Add slide opens fast in big projects.
- Add slide shows the project's slides at once, even in a project with a thousand slides; their previews follow.
