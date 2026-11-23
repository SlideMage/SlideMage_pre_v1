kind: fixed
reason: a title frame whose title starts with a size switch showed "13.716.4 Sustainable ..." in the deck list

alt_blocks.clean_frame_title removed command names but kept their arguments, so `\fontsize{13.7}{16.4}\selectfont`
left its two numbers in the title. The two arguments of `\fontsize` are dropped with it now.

NEW: A frame title that sets its own font size no longer shows the size numbers in the deck list.
- Slide titles such as `{\fontsize{13.7}{16.4}\selectfont My title}` appear as "My title" in the deck list and outline.
