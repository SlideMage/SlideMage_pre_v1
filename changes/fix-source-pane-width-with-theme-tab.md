kind: fixed
reason: direct request: the divider between Source and Preview could not be dragged left while a theme tab was open

The Source pane keeps its files in a QStackedWidget, and Qt's size hints for a stack are the largest of all its pages,
hidden ones too. The theme tab (form, sample slides and source) is much wider than an editor, so for as long as one was
open the Source pane could not be made narrower, and the divider stopped where it was. CurrentPageStack
(ui/kit/widgets.py) asks for the size of the page on show only; the Source pane and the centre column use it. Test in
test_ui_kit_gui.py.

NEW: The divider between Source and Preview can be dragged freely while a theme tab is open.
- The Source pane's minimum width no longer depends on the widest tab you have open.
