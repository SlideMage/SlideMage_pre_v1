kind: new
reason: direct request: close an archived deck, archive decks from the maintenance window, hide archived decks from the switcher

Archiving a deck now closes it (window.reload_decks(closing=...) and centre.decks_rescanned do not follow the archived
deck's file any more, and the remembered last deck is skipped). The Maintenance tasks sheet has an "Archive decks"
page with a tick list; the moves run on a worker like the unused-content archive, and the renderer forgets the decks'
previews. The row titles of the sheet use the sheet-section heading style, and its Cleanup and Updating headings are gone.
The deck switcher and Deck ▸ Switch deck list active decks only; Deck ▸ Archived decks… opens the switcher with the
archived decks only (menus.build_deck_menu(..., archived=True)).

NEW: Archiving decks is easier, and archived decks stay out of the way.
- Archiving a deck closes it.
- Project ▸ Maintenance tasks has an "Archive decks" row: tick any number of decks and archive them in one go.
- The headings of the maintenance tasks stand out from their status lines.
- The deck dropdown and Deck ▸ Switch deck no longer list archived decks; Deck ▸ Archived decks… shows only those.
