kind: fixed
reason: direct request: a side-image slide in the research theme had its picture past the page border and its rotated footnote over the lower border line

With a page border on (\SMPageBorder), sideimageframe puts the picture's top, right and bottom edges on the inner edges
of the border's lines (SlideMage_base.tex: \SMSideImageFrameTop, \SMSideImageFrameRight, \SMSideImageFrameBottom,
\SMSideImageFrameGeometry), and its rotated footnote strip is placed from the bottom, 2.31pt above that line
(beamerthemeSlideMage.sty: \ifSMSideFootnoteFromBottom, \SMSideFootnoteBottom), not hung from the title bar. Themes
without a page border are unchanged.

NEW: Side-picture slides fit the page border.
- In themes with a page border, a slide with a side picture shows the picture right up to the border lines, and its vertical footnote stays inside the lower line.
