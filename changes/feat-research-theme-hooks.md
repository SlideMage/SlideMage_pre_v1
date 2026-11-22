kind: new
reason: direct request: a template in the look of the user's Word research talks, step F1 of docs/plans/research-theme.md

New catalog hooks in latex/SlideMage_setup.tex, all off by default so every existing template renders as before
(checked with tools/framework_regression.py on the manual under slidemage, grayscale and uni-graz):
\SMFrametitleStyle{bar|plain} (plain: no bar and no canvas patches behind the logo, the title's geometry unchanged),
\SMFrametitleAlign{left|center} with the frame key titlealign=left|center (beamerthemeSlideMage.sty: the centred
branch of SMSubsameline, SMNoInlineLogo's skips, the logo as an overlay node SMLogoAnchor), an empty
\SMInstituteLogoPath for a template without a logo (an empty strut keeps the logo's geometry; \SMLogoWidth 0pt),
\SMFooterTextFont, \SMFooterBoxColorDefault{none}, the page border \SMPageBorder with \SMPageBorderWidth,
\SMPageBorderColor, \SMPageBorderInsetTop/Left/Right and \SMPageBorderKinds (its bottom edge is the footer box's
top), and background pictures per kind of frame: \SMSetBackground{content|title|section}{...} and
\SMBackgroundPicture[height, at, xshift, yshift, opacity]{file}, set into a box once per file and height and drawn
through \SMOrigIncludegraphics, so it gets no alt-text entry and no source line. The watermark is now one layer of
the SMLayers background template; \titleframe, sectionframe, \quoteframe, \fullbleedframe and [standout] set their
kind with \SMBackgroundKind. highlightframe colours the title text instead of a bar in the plain style. The setup
comment on where the Fira fonts come from is corrected (the TeX distribution's fira package).

NEW: Templates can now drop the title bar, centre titles, draw a page border and put a picture behind the slides.
- A template can show frame titles without a bar, left-aligned or centred; a single frame can be centred with `[titlealign=center]`.
- A template can do without a logo, draw a thin border around every slide with the footer below it, and hide the footer box.
- A template can put a picture behind its slides, a different one for title, section and other frames, embedded only once in the PDF.
