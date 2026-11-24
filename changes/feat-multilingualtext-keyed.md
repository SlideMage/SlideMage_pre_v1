kind: breaking
reason: direct request: remove the special English/German \multilingualtext; a compatibility run rewrites every use, and the Insert menu offers the general command without the star
compat: multilingualtext-keyed

\multilingualtext (latex/SlideMage_base.tex) takes one argument, the keyed list \multilingualtext{EN={...}, DE={...}},
for any number of languages; the star of the former keyed form is read and changes nothing. The two-argument form
\multilingualtext{English}{German} is gone (\__SM_mlt_pair:nn removed): a list without "=" stops with the error
multilingual-two-arguments, which names the fix. New compat_multilingual.py, registered in compat.CHANGES as
"multilingualtext-keyed" (BREAKS): detect() lists every old call outside a comment, migrate() rewrites
\multilingualtext{A}{B} to \multilingualtext{EN={A}, DE={B}} (the second argument may follow on the next line) and
drops the star, in the project's top-level .tex files, slides (with the frozen versions and slides/archive), snippets
and decks (and decks/archive), not in a compile's temporary decks. transcript._resolve_multilingual_text,
prose_spans (spell checking) and latex_help read the one form; latex_edit's languages entry, "All project languages",
inserts \multilingualtext{EN={...}, DE={...}} with the project's languages, the main one first (insert_multilingual,
multilingual_for; the kind wrap_multilingual_keyed is gone). README, the manual slides 1vn and 1uw and the example
project (migrated) follow. Tests: test_compat_multilingual.py, test_latex_edit, test_insert_popovers_gui,
test_language_tex (the old form fails to render), test_prose_spans, test_spell_check_gui, test_transcript_languages.

BREAKING: \multilingualtext{English text}{German text} no longer compiles. Open the project and choose Update project in the compatibility sheet (or Info -> Project compatibility): it rewrites every such call to \multilingualtext{EN={English text}, DE={German text}} and drops the star of \multilingualtext*{...}, with a backup of every file it changes.

NEW: \multilingualtext has one form for any number of languages.
- Write \multilingualtext{EN={Hello}, DE={Hallo}, FR={Bonjour}}; the deck shows the text of its language, else the project's main language's.
- Insert, "All project languages", writes it with a slot for every language of the project.
- Projects with the old \multilingualtext{English}{German} form are updated by the project compatibility check.
