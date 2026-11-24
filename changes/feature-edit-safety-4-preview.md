kind: fixed
reason: the preview could show an old picture under the label of the slide or reveal step you had just selected

Every preview result carries the pane ticket, the request, the lookup status and the record that supplied the pixels (ui/workspace/preview_view.py, preview_model.py, preview_requests.py). One function picks the page for the selected step at display time and paints it with its label; the reveal bar no longer paints. A pending selection shows Loading, prefetch only warms the decode cache, a fresh lookup replaces the label even when the pixels are identical, reveal scans are keyed by content hash and a batch result keeps its original ticket. The reveal queue reuses the foreground request when its PDF already has every step. Removed _awaiting_step, keep_dimmed and the equal-pages early return.

NEW: The preview's label always describes the picture you see.
- Switching slides or reveal steps while rendering no longer shows an old picture under the new slide's name; it shows Loading until the right page is there.
- A picture from an earlier version or the instructor reference is labelled as such.
