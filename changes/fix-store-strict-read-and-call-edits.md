kind: fixed
reason: direct request: fix A1 and A2 of docs/Code_Review_2026-11-24-v1.0.md, the pre-1.0 code review

A1: an update of a JSON store read it with fileio.read_json(), which returns {} for a file that is not valid JSON, and
then wrote that back. A slide-summary save (alt_images.update_slide_notes) on an alt-text.json with git conflict
markers rewrote it with only "version" and "slides": every image description was gone. fileio.read_json_strict() is
the read for read-modify-write: {} only for a missing file, UnreadableFileError (a ValueError) for bad JSON, bytes
that are not UTF-8 or the wrong JSON type. alt_images (load_store, the save paths, check_writable) and alt_archive
read the store and the archive strictly and raise alt_images.UnreadableStoreError, a NewerStoreError and a
ValueError, so every caller that already leaves a newer store alone leaves a damaged one alone too, with its message.
convert_store leaves a damaged store as it is when a project opens. draft_prompts.set_custom_prompt and qr_code.create
(checked before the code file is written) read their stores strictly; the prompt settings tab shows the error, and
unused_content logs the store error's own message. tests/test_unreadable_stores.py.

A2: slide_rename had three regexes of its own for deck calls, which missed forms the deck parser reads: "Delete
slide" left \SMReview{\slide{...}} (SlideMage writes that wrapper itself), \slide {...} and \conditionalslide [...]
{...} in the decks, and the renames (language, slug, id) did not rewrite \slide {...}, so the deck loaded a file
that was gone. deck_editor.calls_in_text(), rewrite_call_references() and remove_call_references() work on the
parser's call positions; a call alone on its line takes the line (with its wrapper and \r\n), a call sharing its line
is removed with its wrapper, commented-out calls are rewritten but not removed. count_references and
deck_names_referencing count the same calls. tests/test_slide_ids.py.

NEW: A damaged image-description file is no longer overwritten, and deleting or renaming a slide updates every deck call.
- When media/alt-text.json (or the alt-text archive, the draft prompts or the QR code list) cannot be read, for example after a merge conflict, SlideMage refuses to save into it and says so, instead of replacing it with only what was being saved.
- Deleting a slide also removes its calls that are marked for review in a deck or written with a space before the brace; renaming a slide updates those calls too.
