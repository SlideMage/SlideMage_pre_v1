kind: fixed
reason: direct request: with "Deck steps only" on, scrolling to a slide showed its first step even when the version leaves it out

Moving on from the last step of a slide opens the next one at step 1 (going back, at its last step), whatever the
version includes. The bar then offered only the deck's steps, but the preview showed step 1 all the same, e.g. going from
cu8 to sq7 in the Waseda deck. PreviewView._update_reveal now moves such an opening step to the nearest included one
(reveal_steps.snap_to_stops): forward the first included step, back the last one. Only the two opening steps are moved,
so a step you pick yourself stays. Test in test_reveal_steps.py.

NEW: With "Deck steps only" on, scrolling to the next slide opens it at a step the deck includes.
- Going forward, a slide opens at its first included step; going back, at its last included one.
