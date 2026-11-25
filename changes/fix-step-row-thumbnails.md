kind: fixed
reason: direct request: the rows of a slidestep call, such as the Outline, never had a thumbnail

A \slidestep that lists steps is not a "complete" preview, and render_lookup.select answered "missing" for it before
it looked in the store, so the row said "Render this slide in the selected view" and no render could ever fill it. The
store does hold the render of such a unit with every step as a page. preview_thumbnails now asks for it
(`whole_slide` in the request) and shows the page of the last step the call lists: step_thumbnail shrinks that page like
the store's own thumbnail of the last page (made once, kept under .build/step-thumbnails; the last page uses the
store's thumb.webp). The note says "step 2 of 4 of the whole slide". Other incomplete previews (\slidefinal, a slide with
its own frame spec) are unchanged. Test in test_preview_thumbnails.py.

NEW: Slides that you show step by step now have a thumbnail in the slide list.
- A row of a \slidestep shows the page of its last step, once the slide has been rendered in that view.
