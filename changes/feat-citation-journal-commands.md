kind: new
reason: direct request: a \fullcite without the DOI, and short citations with the journal

Three citation commands appended to the house format (latex/SlideMage_citation_default.tex, through \appto on
\SMBibliographyStyle, so bibliography_house.FULL_TEXT is unchanged): \fullcitenodoi (the \fullcite reference with its
DOI, URL and eprint cleared), \parenciteplusjournal ("(Kaiser, 2022, Journal of Financial Economics)") and
\textciteplusjournal ("Kaiser (2022, Journal of Financial Economics)"); an entry without a journal title (a book) gets
no journal. The citation lint knows the three (cited keys are checked), and the accessible transcript renders them
(bibliography.format_citation styles text_journal and paren_journal).

NEW: Three more citation commands: \fullcitenodoi, \parenciteplusjournal and \textciteplusjournal.
- \fullcitenodoi{key} gives the full reference without the DOI or link.
- \parenciteplusjournal{key} gives "(Kaiser, 2022, Journal of Financial Economics)" and \textciteplusjournal{key} gives "Kaiser (2022, Journal of Financial Economics)".
