kind: new
reason: direct request: one command for the bordered, often tilted text boxes that slides drew by hand; the Insert menu reorganized, the QR button folded into it; hover texts on menu entries

\SMTextBox<overlay>[keys]{text} in latex/SlideMage_base.tex: a text box as a zero-space overlay, placed through
\cornerfigure (corner, xshift, yshift; anchor picks the point of the box that sits there, center for a box placed by
its middle), with width (outer width, border included), rotate, border (default SMImageBorderColor) and borderwidth
(default \SMImageBorderWidth), fill (default none), padding (5pt), align, font, textcolor, node and hyphenate (off by
default). Colours and the font go back into braces before they reach the node, so an xcolor expression with commas
({rgb,255:red,146;green,208;blue,80}) works. The text uses each font's own word space instead of TikZ's fixed .3333em,
so a smaller line in the box (a source) is not spaced wide. latex_help.py documents it (test_latex_help checks its keys
against the /SMTextBox pgfkeys family), prose_spans.py spell-checks its text, and the Quick Reference slide lists it.
transcript.py keeps the box's text as a paragraph and drops its overlay and keys; it also drops the position and width
of \parbox[t]{width}{...} (they showed as "[t]") and the angle of \rotatebox{90}{...} (test_transcript_conversion).

The Source view's Insert menu (latex_edit.py, source_view.py): External elements (Hyperlink…, QR…, Code file…), the
Lists and Blocks submenus (\tallitem and \tallitemnobullet are in Lists), Visibility (\conditionalpause,
\SMFinalStateForStudents, \only), then \cornerfigure, \SMTextBox, \shrinklists and the languages entry, which reads
"All project languages" for a project that is not just English and German. The separate QR button is gone; QR… opens
the same sheet. Insert has a `tip` field.

Hover texts: PopoverMenu.add_item and add_submenu take a `tip`; Command has a `tip`, filled from the new
ui/workspace/command_tips.py for every command of the registry (test_commands checks that none is missing), and the menu
bar (QMenu tool tips on), the Compile menu and the slide list's context menus show it. The hand-built menus (tab menu,
preview menu, Rewrite selection, the slide list's block, visibility and move menus, Revert/Update version, Tools,
spelling, the chat's model menu, the side panel picker) have hover texts on their action rows.

Transcript leaks found in the IA2 deck's transcripts (transcript.py): a picture inside a TikZ node's label left
"tikzpicture" (_last_group_start finds a label's own brace group); inline \tikz[...]{...} and \tikz \node...; left
their options (_inline_tikz); "\textbackslash\ Word" lost its space; the "&" and "\\" of align, flalign and the other
aligning maths environments stayed (_math_rows); a list two levels deep inside another kind of list left a NUL
placeholder and lost its items (_render_list parks the outermost list first); \hspace{0.03\linewidth} left "0.03";
\max, \min and the other operator names vanished; \sqrt[2]{x} read "√[2]x" (now "√(x)"); a sub- or superscript of
several characters lost its grouping (r_{i,t} is now r_(i,t)); and a fraction inside a fraction lost its parentheses.
test_transcript_conversion.


NEW: \SMTextBox puts a bordered text box on a slide, and every menu entry explains itself when you hover over it.
- \SMTextBox[corner=nw, xshift=40bp, yshift=-20bp, width=180bp, rotate=-5]{Text} draws a box with the theme's image border, placed like \cornerfigure; fill, border colour and width, padding, alignment and font are keys. \SMTextBox<2->[...]{...} shows it from step 2 on.
- The Insert menu is regrouped: External elements (Hyperlink, QR code, Code file), Lists and Blocks as submenus, Visibility, then corner figure, text box, smaller lists and languages. The QR button moved into it.
- Menu entries in the menu bar, the Compile menu, the slide list's right-click menus, the Insert menu and the other popup menus show what they do when you hover over them.
- The transcript no longer shows "[t]" or rotation angles from boxes on a slide, and it has the text of text boxes.
- The transcript no longer leaks TikZ options, alignment signs or a stray "tikzpicture", keeps every item of deeply nested lists, and reads formulas more clearly (max, min, roots, grouped indices, nested fractions).
