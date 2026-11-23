kind: fixed
reason: after opening another deck, background previews kept rendering the previous deck's slides first

The planner hands the scheduler only a few idle jobs at a time (QUEUE_AHEAD), and jobs already queued kept their
places when another deck was opened, so the open deck's own jobs waited behind the previous deck's. A replan now
drops the queued idle jobs of other decks than the one the new plan starts with (the plan lists their units as
outstanding again); jobs already running finish. The focused slide's other views are left alone.

NEW: The deck you open is the first to get its previews rendered.
- When you switch to another deck, background previews now start with that deck's slides instead of finishing the previous deck's queue first.
- Editing the open deck itself (its footer wording, say) now puts it at the front at once: the planner notices the changed deck file within seconds, drops the renders of the old text that were still queued and plans the deck again.
