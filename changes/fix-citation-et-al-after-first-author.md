kind: fixed
reason: direct request: the standard citation style named two authors before "et al." and set the title in straight quotes

The house citation format (latex/SlideMage_citation_default.tex, mirrored in bibliography_house.py and the generic
preamble of slide_preview.py) already asked for at most three names and one name before "et al." (maxcitenames=3,
mincitenames=1, maxbibnames=3, minbibnames=1). biblatex's authoryear style, however, turns uniquelist on, which
lengthens a truncated list to tell apart entries with the same first author and year: "Berk, Smith, et al. 2019" and
"Berk, Miller, et al. 2019". The options now carry uniquelist=false, so such a list is always "Berk et al." and the
entries are told apart by 2019a and 2019b. The title is now set in typographic quotes (\textquotedblleft and
\textquotedblright in the four custom drivers, book, article, online and report) instead of the straight \textquotedbl;
the example comments follow. Checked with LuaLaTeX and biber runs on four-author entries, citations and bibliography,
and the PDF text (U+201C, U+201D). A deck that redefines \SMBiblatexOptions, or a project citation file made from the
old default, adds uniquelist=false and the new quotes there.

The four drivers also print the a/b letter after the year (\printfield{extradate}): the citations in the text showed
"2025a" while the references of \fullcite and the bibliography showed a bare "2025". biber gives the letter only when the
works cited in that PDF share authors and year, in title order; a single-slide preview that cites one of them shows none.

NEW: The standard citation style names only the first author before "et al." when there are more than three, and sets titles in typographic quotes.
- With more than three authors the citation reads "Berk et al. 2019", also when another entry shares the first author and year (told apart as 2019a and 2019b).
- Titles in references are in curly quotes, not straight ones.
- Two works of the same authors in one year are marked 2025a and 2025b in the references too, when the PDF cites both.
