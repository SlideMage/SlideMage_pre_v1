# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
"""A just-saved slide immediately uses the store's list thumbnail."""
from io import BytesIO
from types import SimpleNamespace

from PIL import Image

from slidemage import dep_hash, preview_target, render_evidence, render_key, render_store
from test_slide_list_gui import item_of, make_list  # noqa: F401 -- fixture


def test_slide_list_shows_a_just_saved_slides_thumbnail_from_the_store(make_list, tmp_path):  # noqa: F811 -- fixture
    (tmp_path / 'slides').mkdir()
    (tmp_path / 'slides/abc-EN-One-current.tex').write_text('Before save', encoding='utf-8')
    listing, window, _ = make_list('\\slide{abc-EN-One}\n')
    ctx = window.project
    source = ctx.slides_dir / 'abc-EN-One-current.tex'
    source.write_text('Just saved', encoding='utf-8')
    store = render_store.RenderStore(ctx, tmp_path / '.build/store')
    try:
        resolver = render_key.Resolver(ctx, dep_hash.HashCache(store.db, store.lock), store, engine_fp=lambda: 'engine')
        window.background = SimpleNamespace(renderer=SimpleNamespace(resolver=resolver))
        row = listing._outline[0].rows[0]
        target = preview_target.for_call(ctx, listing.deck, row.call, row.position, frame_number=row.frame_number)
        unit = render_key.unit_for(target, listing.state.view, listing.state.language)
        manifest = resolver.build_manifest([str(source)])
        inventory = render_evidence.search_inventory(ctx.root, {})
        meta = dict(unit=unit.label, template=unit.template, manifest=manifest.entries, frame_number=unit.frame_number,
                    inventory=render_evidence.inventory_state(inventory, [source]))
        pdf = store.root / 'input.pdf'
        pdf.write_bytes(b'%PDF test')
        png = BytesIO()
        Image.new('RGB', (1920, 1080), 'blue').save(png, format='PNG')
        key = resolver.fast_key(unit)
        store.put(key, pdf, [png.getvalue()], meta)
        listing.preview_source_changed(source)
        listing._refresh_preview_rows()
        shown = listing.tree.data_of(item_of(listing, 'abc'))
        assert shown.thumbnail_verified and not shown.stale_preview
        assert shown.thumbnail == store.thumbnail_path(store.find(key))
        assert shown.thumbnail.name == 'thumb.webp'
    finally:
        store.close()


def test_a_slide_that_needs_its_deck_says_why_it_has_no_thumbnail(make_list, tmp_path):  # noqa: F811 -- fixture
    (tmp_path / 'slides').mkdir()
    (tmp_path / 'slides/abc-EN-Agenda-current.tex').write_text(
        r'\begin{standardframe}{Agenda}\tableofcontents\end{standardframe}', encoding='utf-8')
    listing, window, _ = make_list(r'\slide{abc-EN-Agenda}' + '\n')
    ctx = window.project
    store = render_store.RenderStore(ctx, tmp_path / '.build/store')
    try:
        resolver = render_key.Resolver(ctx, dep_hash.HashCache(store.db, store.lock), store, engine_fp=lambda: 'engine')
        window.background = SimpleNamespace(renderer=SimpleNamespace(resolver=resolver))
        listing._refresh_preview_rows()
        shown = listing.tree.data_of(item_of(listing, 'abc'))
        assert shown.thumbnail is None
        assert 'table of contents or agenda' in shown.thumbnail_note and 'Compile the deck once' in shown.thumbnail_note
    finally:
        store.close()


def test_a_slidestep_row_shows_the_page_of_its_last_step_from_the_whole_slides_render(make_list, tmp_path):  # noqa: F811
    (tmp_path / 'slides').mkdir()
    (tmp_path / 'slides/abc-EN-One-current.tex').write_text('Steps', encoding='utf-8')
    listing, window, _ = make_list('\\slidestep{abc-EN-One}[instructor]{2}\n\\slidestep{abc-EN-One}[instructor]{3}\n')
    ctx = window.project
    source = ctx.slides_dir / 'abc-EN-One-current.tex'
    store = render_store.RenderStore(ctx, tmp_path / '.build/store')
    try:
        resolver = render_key.Resolver(ctx, dep_hash.HashCache(store.db, store.lock), store, engine_fp=lambda: 'engine')
        window.background = SimpleNamespace(renderer=SimpleNamespace(resolver=resolver))
        one, two = (listing.tree.data_of(item_of(listing, 'abc', nth)) for nth in (0, 1))
        pages = []
        for colour in ('red', 'green', 'blue'):                  # the whole slide's render: one page per step
            png = BytesIO()
            Image.new('RGB', (1920, 1080), colour).save(png, format='PNG')
            pages.append(png.getvalue())
        for row in (one, two):                                   # the planner renders each call's unit with every step
            target = preview_target.for_call(ctx, listing.deck, row.call, row.position, frame_number=row.frame_number)
            unit = render_key.unit_for(target, listing.state.view, listing.state.language)
            manifest = resolver.build_manifest([str(source)])
            inventory = render_evidence.search_inventory(ctx.root, {})
            meta = dict(unit=unit.label, template=unit.template, manifest=manifest.entries, frame_number=unit.frame_number,
                        inventory=render_evidence.inventory_state(inventory, [source]))
            pdf = store.root / 'input.pdf'
            pdf.write_bytes(b'%PDF test')
            store.put(resolver.fast_key(unit), pdf, pages, meta)
        listing._refresh_preview_rows()
        step2, step3 = (listing.tree.data_of(item_of(listing, 'abc', nth)) for nth in (0, 1))
        assert step2.thumbnail is not None and step2.thumbnail.name.endswith('-002.webp')       # page 2: made once, kept
        assert step3.thumbnail is not None and step3.thumbnail.name == 'thumb.webp'            # the last page: the store's own
        assert 'step 2 of 3' in step2.thumbnail_note and 'step 3 of 3' in step3.thumbnail_note
        shown = Image.open(step2.thumbnail).convert('RGB')
        assert shown.getpixel((shown.width // 2, shown.height // 2))[1] > 100 > shown.getpixel((shown.width // 2, shown.height // 2))[0]   # green
    finally:
        store.close()
