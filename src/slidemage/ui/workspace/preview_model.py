# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""What the Preview pane remembers, apart from what it draws (review item D1).

The pane (preview_view.PreviewPane) owns the widgets, the timers, the worker threads and the Qt signals that hand a
result from a worker back to the GUI thread. The state those results land in lives here, in plain Python classes
without widgets or timers (QImage and QPixmap stay in the values):

- `DisplayCache`: decoded pages of this session's saved renders, shown while a return visit is validated.
- `ReadAhead`: the stored pages of the deck's view, read ahead by a worker of its own.
- `StepState`: the page lists of all-steps renders, the step picked per slide, the scans of the slides.
- `Lookups`: the render store lookups out per slot, and the chooser's answer for the slide on show.
- `AdhocBuffer`: the latest render of the editor's buffer (a temporary page).

`PreviewModel` holds one of each and says what drops when the selection, the view or the language changes.

Threads: every method runs on the GUI thread, except `preload_page` (it runs on the read-ahead worker, and only
reads what it is given). Work the pane hands to its executors stays there; results come back by Qt signal, and
the signal's slot calls into this module on the GUI thread. No method locks: nothing here is shared with a worker.
"""
from __future__ import annotations

import hashlib
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap

from ... import render_lookup, slide_snapshot
from ...preview_requests import PreviewRequest, SourceRevision

DISPLAY_WIDTH = slide_snapshot.FULL_SIZE[0]   # a page held for display is at most a render's full width: a large or
# high-DPI pane shows that much, so a smaller copy would look softer than the current page
DISPLAY_ENTRIES = 12     # pages held decoded for display ...
DISPLAY_BYTES = 64 << 20 # ... and at most this much memory for them (width x height x 4 each)
PREFETCHED = 20          # stored pages of the nearest slides held decoded, ready for the next slide (about 8 MB each)
PRELOAD_BYTES = 512 << 20   # stored page images of the rest of the deck's view held compressed, decoded when shown
PRELOAD_PAUSE = 0.01     # seconds the read-ahead worker rests before each store lookup, so the GUI thread gets its turn
PRELOAD_RETRY = 120.0    # seconds before a slide whose store had no page is asked again


@dataclass
class Shown:
    """A decoded whole-slide page of a saved render, as it was when it was made."""
    pixmap: QPixmap
    mtime: int                      # of the slide's source file
    content_hash: Optional[str]     # of the text rendered (the saved file's)
    image_hash: str                 # of the bytes the pixels came from: the same image is never decoded twice


class DisplayCache:
    """Decoded pages for display, newest last: (target.key, view, language) -> Shown. GUI thread only. Only saved
    whole-slide renders go in (never a draft or a part of a slide), at display size and within a byte budget. What
    is held is not current: only the selection's validation makes a page current; the revision only says whether
    the page may be shown, marked as being checked, while that runs."""

    def __init__(self) -> None:
        self._items: OrderedDict[tuple, Shown] = OrderedDict()

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, key) -> bool:
        return key in self._items

    @property
    def bytes(self) -> int:
        return sum(item.pixmap.width() * item.pixmap.height() * 4 for item in self._items.values())

    def get(self, key: tuple) -> Optional[Shown]:
        item = self._items.get(key)
        if item is not None:
            self._items.move_to_end(key)
        return item

    def put(self, key: tuple, pixmap: QPixmap, mtime: int, content_hash: Optional[str], image_hash: str) -> QPixmap:
        """Keep `pixmap` at display size; the pixmap held (to show) is returned."""
        if pixmap.width() > DISPLAY_WIDTH:
            pixmap = pixmap.scaledToWidth(DISPLAY_WIDTH, Qt.TransformationMode.SmoothTransformation)
        self._items[key] = Shown(pixmap, mtime, content_hash, image_hash)
        self._items.move_to_end(key)
        while len(self._items) > 1 and (len(self._items) > DISPLAY_ENTRIES or self.bytes > DISPLAY_BYTES):
            self._items.popitem(last=False)
        return pixmap

    def clear(self) -> None:
        self._items.clear()


def display_pixmap(pixmap: QPixmap) -> QPixmap:
    """`pixmap` at most DISPLAY_WIDTH wide."""
    if pixmap.width() > DISPLAY_WIDTH:
        pixmap = pixmap.scaledToWidth(DISPLAY_WIDTH, Qt.TransformationMode.SmoothTransformation)
    return pixmap


def preload_page(background, target, view: str, language: str, data: Optional[bytes], decode: bool):
    """(bytes, digest, QImage or None) of the stored whole-slide page, or None. READ-AHEAD WORKER THREAD: `data`
    is the image already held (then only decoded), else the store is asked; `decode` decodes it too."""
    if data is None:
        time.sleep(PRELOAD_PAUSE)
        renderer = background.renderer
        if renderer is None:
            return None
        try:
            spec = PreviewRequest(target, SourceRevision.capture(target.source_path), view, language)
            _state, record = render_lookup.select(dict(resolver=renderer.resolver, unit=spec.unit, spec=spec), strict=False)
            data = renderer.store.page(record, record['pages']) if record is not None else None
        except (OSError, ValueError):
            return None
        if data is None:
            return None
    image = None
    if decode:
        image = QImage()
        if not image.loadFromData(data):
            return None
    return data, hashlib.sha256(data).hexdigest(), image


class ReadAhead:
    """The stored pages of the deck's view, read ahead outward from the slide on show: the nearest PREFETCHED decoded
    (ident -> (QPixmap, digest)), the others as compressed images (ident -> (bytes, digest), at most PRELOAD_BYTES).
    Keyed with the file's mtime, so they outlive a change of slide, unlike the lookups, and the slide scrolled or
    clicked to shows at once. One deck, view and language: `context`. GUI thread only; the reads themselves run on
    the pane's prefetch executor (`preload_page`), their futures are kept here to be cancelled."""

    def __init__(self) -> None:
        self.prefetched: OrderedDict = OrderedDict()
        self.compressed: dict = {}
        self.compressed_bytes = 0
        self.rank: dict = {}              # ident -> its place in the read-ahead order (0 = nearest)
        self.context: Optional[tuple] = None   # (deck name, view, language) the held pages are of
        self.missing: dict = {}           # ident -> when the store had no page for it
        self.prefetching: dict = {}       # ident -> Future, queued or running

    def drop(self) -> None:
        """Forget the pages read ahead (another deck, view or language; the pane closes). Python objects only."""
        for future in self.prefetching.values():
            future.cancel()
        self.prefetching.clear()
        self.prefetched.clear()
        self.compressed.clear()
        self.compressed_bytes = 0
        self.rank = {}
        self.missing = {}
        self.context = None

    def switch_context(self, context: tuple) -> None:
        """Another deck, view or language than the held pages' drops them all."""
        if context != self.context:
            self.drop()
            self.context = context

    def cancel_queued(self) -> None:
        """Reads queued for the order of before are dropped (the running one stays)."""
        for ident, future in list(self.prefetching.items()):
            if future.cancel():
                del self.prefetching[ident]

    def plan(self, order: list, now: float) -> list:
        """`order`: [(target, ident)], nearest first. Ranks them, lets go of the decoded pages that are no longer
        among the nearest PREFETCHED, and returns [(target, ident, decode, held bytes or None)] to read: what is
        not read, being read, or known missing (for PRELOAD_RETRY seconds). The caller submits them and records
        each future in `prefetching`."""
        self.missing = {i: at for i, at in self.missing.items() if now - at < PRELOAD_RETRY}
        self.rank = {ident: rank for rank, (_other, ident) in enumerate(order)}
        near = {ident for _other, ident in order[:PREFETCHED]}
        for ident in [i for i in self.prefetched if i not in near]:
            del self.prefetched[ident]
        reads, seen = [], set()
        for other, ident in order:
            decode = ident in near and ident not in self.prefetched
            held = self.compressed.get(ident)
            if (ident in self.prefetching or ident in seen or ident in self.missing
                    or not decode and held is not None):
                continue
            seen.add(ident)
            reads.append((other, ident, decode, held[0] if held is not None else None))
        return reads

    def arrived(self, context, ident, found) -> bool:
        """A read finished (its result is `found`: (bytes, digest, QImage or None) or None). True when a page was
        newly decoded and held for `ident`."""
        self.prefetching.pop(ident, None)
        if context != self.context:
            return False
        if found is None:
            self.missing[ident] = time.monotonic()
            return False
        data, digest, image = found
        self.keep_compressed(ident, data, digest)
        if image is None or ident in self.prefetched or self.rank.get(ident, PREFETCHED) >= PREFETCHED:
            return False
        self.hold_decoded(ident, display_pixmap(QPixmap.fromImage(image)), digest)
        return True

    def keep_compressed(self, ident, data: bytes, digest: str) -> None:
        """Hold the compressed image of `ident`; beyond PRELOAD_BYTES the pages farthest from the slide on show
        give way (or this one, when it is the farthest)."""
        if ident in self.compressed:
            return
        rank = self.rank.get(ident, len(self.rank))
        while self.compressed and self.compressed_bytes + len(data) > PRELOAD_BYTES:
            farthest = max(self.compressed, key=lambda i: self.rank.get(i, len(self.rank)))
            if self.rank.get(farthest, len(self.rank)) <= rank:
                return
            self.compressed_bytes -= len(self.compressed.pop(farthest)[0])
        self.compressed[ident] = (data, digest)
        self.compressed_bytes += len(data)

    def page(self, ident, context: tuple) -> Optional[tuple]:
        """(QPixmap, digest) of a page read ahead for `ident` in `context`: decoded already, or decoded now from
        its bytes (a few milliseconds), or None."""
        if self.context != context:
            return None
        if ident in self.prefetched:
            self.prefetched.move_to_end(ident)
            return self.prefetched[ident]
        held = self.compressed.get(ident)
        if held is None:
            return None
        pixmap = QPixmap()
        if not pixmap.loadFromData(held[0]):
            return None
        entry = (display_pixmap(pixmap), held[1])
        self.hold_decoded(ident, *entry)
        return entry

    def hold_decoded(self, ident, pixmap: QPixmap, digest: str) -> None:
        """Keep a decoded page; at most PREFETCHED, the longest unused giving way (scrolling without a rest decodes
        page after page; the rest re-centres them on the slide on show)."""
        self.prefetched[ident] = (pixmap, digest)
        self.prefetched.move_to_end(ident)
        while len(self.prefetched) > PREFETCHED:
            self.prefetched.popitem(last=False)


class PreviewModel:
    """The state of one Preview pane. The pane calls the `invalidate_*` method that says what changed."""

    def __init__(self) -> None:
        # Decoded pages of this session's saved renders, shown while a return visit is validated.
        self.pixmaps = DisplayCache()
        self.ahead = ReadAhead()

    def close(self) -> None:
        """The pane closes: let go of everything held. Python objects only (the C++ widget may be gone)."""
        self.ahead.drop()
        self.pixmaps.clear()
