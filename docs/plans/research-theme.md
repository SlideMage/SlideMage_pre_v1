# Plan: a research-presentation theme (the look of the IHS3 talks)

Status: **building, 2026-11-23** (the user's go with a second round of answers, section 7): everything on the
separate branch `feat/research-theme-hooks`, not merged (section 6). Seal finished (v4b4, section 2). Theme key
`stefanpalan-research`. Example deck: Waseda.

Request (2026-11-22): "create a SlideMage template for my research presentations that looks like the pdfs in
`D:\uniCLOUD\#CurrentWork\IHS3 - Intervention\Presentations\`, for example `2026-10-15_Cluj_Keynote_60min_EN.pdf`.
Start by inventorying, then draw up a plan." The user's own points:
background image (the University seal), a border, a footer that fits under the border with no visible box, frame titles
centred or left-aligned without a box, and ideally the frame types decks already use, given this look.

## 1. Inventory of the reference decks

Eleven decks, Feb–Nov 2026, all made in Word (`Microsoft Word für Microsoft 365`, A4-wide 16:9 page, 1058.28 × 595.32 pt
= 37.3 × 21.0 cm). They all share one look; the Cluj keynote (116 pages) was measured. All values below are converted to
beamer's 16:9 page (160 × 90 mm) by the factor 2.333, so they can be used as they are.

| Element | Word deck | In beamer units |
|---|---|---|
| Font | Calibri throughout (regular, bold, italic) | layout profile, see decision D2 |
| Border | black rectangle, line 1.44 pt | 0.62 pt line; centre of the line 10.6 pt in from left and right, 13.6 pt from top and bottom (≈ 3.7 / 4.8 mm) |
| Frame title | Calibri Bold 28, black, no box, no logo | ≈ 12 pt bold; top of the letters ≈ 36 pt below the page top; left edge 18.3 pt (≈ 7.7 pt inside the border) |
| Title alignment | left on content pages; centred on Outline, Research questions, Method, Conclusion, Treatments, … | a per-frame choice plus a deck default |
| Body text | Calibri 26, black | ≈ 11.1 pt, i.e. SlideMage's 11 pt body |
| Bullets | an en dash / minus, black (gray `#808080` on finished outline items); level 2 text indented +14.6 pt | `\SMBulletSymbol` with `\textendash` |
| Footer | below the border, no box: left "*Deck title (Author, University of Graz)*" in Calibri Italic 12; right the slide number, italic | ≈ 5.1 pt italic; baseline ≈ 6 pt below the border's bottom line |
| Page number | counts slides, not PDF pages (overlays share a number); none on the title page | SlideMage's `\insertframenumber` already does this |
| Accent colours | blue `#0070C0` (current outline part, links), red `#C00000` (emphasis in boxes), gray `#808080` (finished outline parts) | palette |
| Seal, title and divider pages | the whole seal, centred; Word's *image* is page-high (591 pt of 595) but includes the scan's paper margin: the seal's ink is 489 of its 600 px, so the seal is 0.81 × the page height. Very faint: darkest ink `#EEEEEE` (≈ 7 % black) | centred, `height=0.81\paperheight` (the seal PDF is cropped to the ink), opacity 0.07 — corrected 2026-11-23 after the user saw it too large at 0.99 |
| Seal, content pages | only the lower-right quarter shows: Word's 299 × 297 px crop starts at pixel (293, 303) of the 592 × 600 scan, i.e. at the seal's centre, and is scaled to 670 pt (2.24 pt/px) at the page's top-left corner. So the seal's centre is the page's top-left corner and its diameter 490 px × 2.24 = 1098 pt = 1.85 × the page height | `height=1.85\paperheight, at=current page.north west` (was 2.25, from the image instead of the ink) |
| Pictures and charts | plain, often with a thin dark-gray frame (0.75 pt `#191919`); source lines 11 pt under them | `\SMImageBorder` exists; source text = footnote-size note |
| Text boxes | thin black outline, white fill, bold first line (Cluj p. 7, 13) | a block variant without a colour bar |

Slide types seen (Cluj page numbers):

1. **Title** (p. 1): title centred bold ≈ ⅓ down; author italic; affiliation small; venue line ("conference | place |
   date") larger, near the bottom. Full seal. Border. No footer.
2. **Paper title** (p. 6, 19, 35): two-line paper title, authors with superscript affiliations (own name underlined),
   affiliation list small, a row of institution logos, the journal line. Full seal. Border. No footer.
3. **Study divider** (p. 42, 75–84): "Study 1" plus a big bold two-line title, centred, and the full citation in small
   text under it. Full seal. Border. Footer present.
4. **Content, left title** (p. 2, 13, most pages): bullets left, picture or text box right (two columns).
5. **Content, centred title** (p. 5 Outline, p. 7 Research questions, p. 8 Method, conclusions).
6. **Outline with progress** (p. 4, 5, 18, 34, 59): the parts as a list; the current part blue, finished parts gray,
   coming ones black; each part has a small citation line under it.
7. **Big table / regression output** pages: title left, table right, notes in small text.
8. **References** (last page): small hanging list.

The other decks (Halle, AEEW, NTU) follow exactly this: the footer carries the paper title and the author list
(own name underlined).

## 2. The University seal

- `D:\uniCLOUD\Vorlagen\Uni-Siegel Original HighRes NoBackground.png`: 723 × 732 px RGBA, ink box 647 × 648 px,
  anti-aliased edges, black on transparent.
- The Word decks embed a **different scan**: 592 × 600 px, gray paper speckle, slightly heavier, rounder strokes. The
  faint print hides the speckle and the low resolution; at 7 % ink the strokes simply look soft.
- At the content-page scale (2.25 × page height) even the 723 px file has only ≈ 90 dpi on a 16:9 beamer page, so it
  would look soft or stair-stepped up close.

**The approach taken:** vectorize the seal. Trace the PNG to curves (potrace: smooth Bézier outlines, `alphamax` ≈ 1.2
for rounder corners, small speckles removed with `turdsize`), write it as a one-colour vector PDF, and draw it in
TikZ at any size with an `opacity` (≈ 0.07). That gives crisp, rounded shapes at every scale, a tiny file (tens of kB
instead of a 5 MB-per-deck raster), and the ink level is one number in the template. If the trace loses detail (the
lion, the book, the small lettering), the fallback is a 4 × Lanczos upscale with a light blur and the alpha rebuilt from
the result (a smooth 2900 px PNG; made as v5, not chosen).

**Done 2026-11-22/23 (step 1, first round).** Sources found: the user's PNG; the Word decks' embedded scan (extracted
from the Cluj PDF); and `D:\uniCLOUD\Vorlagen\Logovorlagen_MAC_PC\University_of_Graz_seal.svg`, a clean vector of the
**modern, redrawn** seal (plain rings, "FRANCISCEA", no chevron wreaths — a different design from the PNG and the Word
decks). The Word scan has *more* detail than the PNG (book pages, mane hatching): that, not only the faint print, is
why the PDFs look better. Versions, made with `potracer` in a scratch venv (`trace.py`: Lanczos upscale, Gaussian,
threshold, potrace; note that potracer inverts the bitmap itself, so the script passes `~bmp`):
v1 the modern SVG; v2 trace of the PNG, faithful; v3 trace of the PNG, rounder/heavier; v4 trace of the Word scan;
**v4b trace of the Word scan, finer (6× upscale, σ 2.2, alphamax 1.15, turdsize 40) — recommended**; v5 smoothed
4× raster of the PNG. All, with the scripts and two comparison sheets (`seal_detail.png`,
`seal_mockups_7pct.png`), are in `D:\Dropbox\repos\slidemage-theme-stefanpalan-research\work\seal\` (outside the public
repository). The user chose v4b (2026-11-23).

**Round 2 (2026-11-23), variants of v4b** (`trace2.py`, sheets `round2_whole.png`, `round2_closeups.png`,
`round2_title_7pct.png` in the same folder). The scan was measured first: round to 0.46 % (about 1 px) and centred to
0.3 px, so no visible correction is needed. Variants: v4b1 lighter strokes (threshold 0.58); v4b2 heavier strokes
(0.42), closest to the Word print; v4b3 smoother and rounder (σ 3.4, alphamax 1.3); v4b4 sharper with more hatching
(σ 1.5, alphamax 1.0); v4b5 trued to an exact circle, centred, everything outside the outer ring erased, small specks
removed; v4b6 trued and soft.

PNGs of all seven (2026-11-23, `to_png.py`): `work\seal\png\seal_<variant>.png`, each 3000 × 3000 px, black ink on
transparent, the seal centred with its larger side fitted to 2940 px (30 px margin). The untrued variants keep the
scan's 0.5 % width excess (2940 × 2925); v4b5/v4b6 are exactly round (2940 × 2940). The first trued version had
over-corrected (0.4 % too tall): the ellipse fit on the chevron tips was replaced by an axis-aligned stretch measured on
the seal's outer box at 4× resolution.

**Chosen (2026-11-23): v4b4 sharp** (more detail: book pages, mane hatching). Copied to the theme as
`schemes/scheme_stefanpalan_research/seal.pdf` (vector, 263 kB, used by the template) and `seal.png` (3000 px,
for reference). A trued version of it can be made with `trace2.py ... true` if the 0.5 % oval ever shows. The scheme PDF is cropped
to the seal's outer edge (`crop_pdf.py`), so `\includegraphics[height=...]` sizes it by diameter.

**Exports for use outside SlideMage (2026-11-23, user's request; `export.py`):** `work\seal\export\`, each in
`black`, `white` (dark backgrounds) and `grey07` (`#EEEEEE`, the decks' 7 % background tone, for programs without
opacity such as Word): `UniGraz-Seal_<colour>.svg` and `.pdf` (vector, cropped to the seal, 100 mm wide), and
transparent PNGs `UniGraz-Seal_<colour>_<256|512|1024|2048|4096>px.png` (width; the height is 0.5 % less).

**Packaging note:** `work/` is not allowed in a theme package (`docs/THEME_PACKAGE.md`, "Nothing else"). Before the
first release move it out of the repository folder or rename it `.work/` (dot folders are not packed) and keep it out
of git, or keep it in git but have the packing tool skip it — decided in step T1 (section 6).

Both files are the University's: they go only into a **private** theme repository, like the Uni Graz logo
(`docs/THEME_PACKAGE.md`, "Private themes stay out of the catalogue").

## 3. What SlideMage can do today, and the gaps

Read in `latex/SlideMage_setup.tex` (the hook catalog), `latex/beamerthemeSlideMage.sty`, `latex/SlideMage_base.tex`
(v0.17.40), `src/slidemage/themes.py`, `compiler.py` and the Uni Graz theme 1.2.1.

**Already settable by a template:** palette, colour roles and modes; `\SMBulletSymbol` (an en dash is the documented
example) and `\SMBulletColor`; title-bar and footer-box colours, footer box height and text size; frame-title paddings
(`\SMFrametitleTopPadding` …); the Top Margin (`\SMTopMargin`); text margins; title-frame and section-frame heights;
the `[standout]` fill (role `standout_fill`). A deck hides footer parts with `\SMFooterHide`.

| Gap | Today | Needed |
|---|---|---|
| G1 Title without a box | the title is a full-width `beamercolorbox` bar with the logo (plus a white patch and a redraw) at its right end | no fill, no logo; same geometry |
| G2 Title alignment | always left | `left`/`center`, deck default plus per frame |
| G3 Page border | none | a rectangle: insets, width, colour, per frame kind |
| G4 Background per frame kind | only the watermark: one template, reset on every frame | seal (or any picture) per kind, composed with border and watermark |
| G5 Footer without box, under the border | a filled box; only the text size is a hook | box `none`, italic text; content unchanged (D6) |
| G6 Title and paper-title frame | `\titleframe{title}{subtitle}` in a coloured box, `\Huge`/`\Large` hard-coded | a plain style with author, affiliation, logo row, venue/journal |
| G7 Divider frame | `sectionframe` = coloured bar + body | plain style: centred big title, body under it, full seal |
| G8 Fonts in themes | a theme may ship only its template, layout profile and `schemes/`; fonts are found by file name in the TeX distribution | `fonts/` in a theme package, found by every compile, preview, snapshot and export |
| G9 Outlined text boxes | blocks always have a coloured title bar | deferred (C4) |

Out of scope (D5): the coloured progress outline.

## 4. Approach (decided: A)

New **catalog hooks in the framework**, each off by default so every existing template renders byte-identical, and a
theme that only sets values. Decks keep `standardframe`, `titleframe`, `sectionframe`, …; switching the template
switches the look. This follows `docs/plans/template-owned-layout-and-own-theme.md` ("the framework keeps the frame-type
commands; templates set the values those commands read").

## 5. Design

Names are proposals. Each new name goes into the catalog in `SlideMage_setup.tex` with a comment, into the hover help,
and into the inventory of `docs/plans/theme-editor.md` (which already lists "frame title alignment" and "logo
placement" as gaps).

### 5.1 Frame title: style and alignment (G1, G2)

- `\SMFrametitleStyle{bar|plain}` (default `bar`). `plain` keeps the **geometry** of the title bar (the
  `beamercolorbox` of the `SMSubsameline` and `SMNoInlineLogo` templates), so the automatic Top Margin, the
  side-footnote strip, the section-frame probe and `\SMContentTopShift` stay valid; it only leaves out the fill and the
  logo (the in-flow `\SMInstituteLogo`, the white patch and the redraw of the frametitle hook, sty ~1244–1330).
- A theme without a logo must be legal: an empty `\SMInstituteLogoPath` means "no logo". Three places assume a logo
  today: the width measurement (`\settowidth{\SMLogoWidth}{\includegraphics…}`, base ~909); the derived
  `\SMTitleBarBottomAlign` (base ~327, computed from `\SMLogoHeight`; without a logo it must come from the title's own
  box); and `\colorlet{SMColorA}{\SMTitleBoxColor}` (sty ~220), which must accept `none`.
- `\SMFrametitleAlign{left|center}` (default `left`) and a frame key `titlealign=left|center`, defined with
  `\__SM_add_frame_key:nn` (sty ~300) and written `\begin{standardframe}[t,titlealign=center]{Outline}`:
  `standardframe` passes its option to beamer's frame (`\SMOpenFrame`, base ~1847), so no new argument. Centring uses
  symmetric left/right skips (with a logo, the logo column is reserved on both sides, so the title is centred on the
  page).
- The title's font (today `\large\bfseries`, ≈ the Word decks' 12 pt) and its position (`\SMFrametitleTopPadding`,
  `\SMFrametitleLeftPadding`) are existing hooks; the theme sets them to the measured values (section 1).

### 5.2 Page border and footer (G3, G5)

- `\SMPageBorder{on|off}` (default off), `\SMPageBorderWidth`, `\SMPageBorderColor`, insets
  `\SMPageBorderInsetTop/Left/Right`. The **bottom inset is not a number of its own: it equals `\SMFooterBoxHeight`**,
  so the border's bottom edge lies on the footer box's top edge. With the footer box fill `none`, the footer text then
  sits in the strip under the border, as in the Word decks, and footnotes (placed above the footer box by
  `\SMFootnoteFooterGap`) stay inside the border with no new geometry. The theme sets `\SMFooterBoxHeight` to the
  measured 13.6 pt.
- Footer box `none`: `\SMFooterBoxColorDefault{none}`. The box is a TikZ node `fill=\SMFooterBoxColor` (sty ~2231),
  where `none` already means no fill, but the colour also goes through the role code (`\SM@rolehook{footer_fill}`,
  setup ~471) and through `highlightframe`'s own footer colour; both need a `none` case.
- `\SMFooterTextFont` (default empty) beside `\setbeamerfont{frame footer}{size=\SMFooterTextSize}` (base ~2289); the
  theme sets `\itshape`. The content (left text, slide id and version, number) is unchanged (D6).
- The border is drawn in the background layer (5.3), so slide content covers it where they overlap.

### 5.3 Background layers (G4)

- Today the watermark code sets beamer's `background` template on **every** frame (`\BeforeBeginEnvironment{frame}`,
  sty ~380). It becomes one template, `SMLayers`, that draws in this order: the picture of the frame's **kind**, the
  border (if on for that kind), the watermark (if on). By default there is no picture and no border, so only the
  watermark is left, as today.
- Kinds: `content` (default), `title` (`\titleframe`), `section` (`sectionframe`), `none` (`[standout]`,
  `\quoteframe`). Each frame type sets its kind in a global macro, reset when its frame ends.
- `\SMSetBackground{<kind>}{<TikZ code>}`, and a helper `\SMBackgroundPicture[height=…, at=…, shift=…, opacity=…]{file}`
  that clips to the page. `\SMPageBorderKinds{content,title,section}` says on which kinds the border is drawn.
- Wrapped in `\SMArtifactBegin{/Type /Background}` (tagged PDF), like the title frame's box.
- **The seal is embedded once per PDF** (a saved image resource, not a fresh `\includegraphics` on each page). Test: a
  100-page deck grows by less than the seal file's 263 kB.
- Dark mode: modes may change colours and the logo (theme-editor decision 6), so the picture and its opacity may differ
  per mode. The research theme starts with light only (choice C3).

### 5.4 Title and paper-title frame (G6)

- `\titleframe` becomes `\NewDocumentCommand{\titleframe}{O{} m m}`, so every existing call works unchanged. Keys:
  `author`, `affiliation`, `logos={a.pdf,b.png,…}`, `logoheight`, `venue` (also the journal line).
  `\SMTitleframeStyle{box|plain}` (default `box` = today) and font hooks `\SMTitleframeTitleFont` (today
  `\Huge\bfseries`), `\SMTitleframeSubtitleFont` (today `\Large`), `…AuthorFont`, `…AffiliationFont`, `…VenueFont`.
- `plain`: no box, no logo; centred title, subtitle, author (italic), affiliation (small), an evenly spread row of
  logos at one height, the venue near the bottom; kind `title` (full seal); still `[plain]` (no footer), like the Word
  title pages. In the `box` style the new keys are placed under the subtitle in the same order, so they are useful
  there too.
- The **paper-title slide** (Cluj p. 6) is the same command: the superscript affiliation marks and the underlined own
  name are written in the key text (`\textsuperscript{a,b}`, `\underline{…}`).

### 5.5 Divider frame (G7)

`\SMSectionframeStyle{bar|plain}` (default `bar`). `plain`: the title centred, large and bold (font hook
`\SMSectionframeTitleFont`), the body (the citation) centred under it, footer kept, kind `section` (full seal). The
"Study 1" line is part of the title (`Study 1\\ Can information …`).

### 5.6 Frames that touch the page edge, in a bordered theme (choice C1)

Proposed: `sideimageframe`'s image stops at the border's inside edge; `\quoteframe`'s block is inset to the border;
`[standout]` keeps a full-page fill and no border; `highlightframe` in the plain title style colours the title text with
`SMHighlightColor` instead of a bar. All of this applies only while the border or the plain style is on.

### 5.7 Fonts in themes (G8)

- **Package rules** (`themes.check_names`, ~139; `docs/THEME_PACKAGE.md`): allow a top-level `fonts/` with `.otf` and
  `.ttf` files only, plus licence texts; a `fonts/` without a licence file is refused. The theme export
  (`theme_export.py` ~131, which copies `schemes/` today) copies `fonts/` too.
- **Finding the fonts.** Profiles load fonts **by file name** (`\setsansfont{FiraSans-Light.otf}`), which luaotfload
  resolves through kpathsea; `compiler.build_env` (~677) only extends `TEXINPUTS`, which fonts do not use. A spike
  decides between (A) the theme's `fonts/` on `OPENTYPEFONTS`/`TTFONTS` in `build_env`, and (B) the compile wrapper
  passing the theme's font folder to fontspec's `Path=`. It must work on MiKTeX (the user's) and TeX Live, in a compile
  and in a preview.
- **Previews** (`docs/PREVIEW_RENDER_EQUIVALENCE_CONTRACT.md`): the new env var or folder is an accepted input
  (`preview_build.py` ~71/261/331 list the env keys it records), and the render digest includes the font files, so a
  font update renders again. **Deck snapshots** copy the fonts (they compile without theme folders). **Export LaTeX**
  copies them, with a working path in the exported folder.
- **Maths stays as in Uni Graz** (user, 2026-11-23): every trial profile keeps the `fira` profile's maths block
  unchanged: `no-math`, `\usefonttheme[onlymath]{serif}` (Latin Modern / Computer Modern maths) and `\text{}` in upright
  Computer Modern. No `unicode-math`, no maths fonts to ship. Only the **text** font (and the code font, if wanted) is
  compared.
- **Candidates** (text families with Greek, free licences that allow shipping them with the licence text — SIL Open
  Font Licence; check each at download): Fira Sans (the default, nothing to ship); **Carlito** (metric-compatible with
  Calibri, the Word decks' font); Lato; Noto Sans; IBM Plex Sans; Source Sans 3; Open Sans.
- **Fira stays the framework's default** (C2, user, 2026-11-23): it comes from the TeX distribution (MiKTeX's `fira`
  package, installed on demand: `kpsewhich FiraSans-Light.otf` finds
  `…\MiKTeX\fonts\opentype\public\fira\`), not from SlideMage's installer as `SlideMage_setup.tex` (~line 42) claims;
  that comment is corrected in F1. A theme ships fonts **only when it deviates** from Fira, so uni-graz needs nothing.

## 6. Steps

**Branch policy (user, 2026-11-23): "Build everything on a separate branch for the time being, so the main app remains
untouched."** All SlideMage work (F1, F2, F3) goes onto the one branch `feat/research-theme-hooks` (worktree
`.claude/worktrees/research-theme`), pushed but **not merged and without a PR to `develop`** until the user says so.
The theme only works with a SlideMage run from that branch (`PYTHONPATH=<worktree>/src` with the venv, or the worktree's
`latex/` as `$SLIDEMAGE_LATEX`). Each step still gets its `changes/` fragment, so a later merge needs no rework.
Go given 2026-11-23.

**F1. SlideMage: title, border, footer and background hooks** (5.1–5.3, 5.6). Tests: the defaults change nothing (`tools/framework_regression.py`:
the manual and the design handbook under `slidemage` and `grayscale`, plus uni-graz, byte-identical); each hook has an
effect (small decks compiled in the test suite: plain title left and centred, no logo, border on and off per kind,
footer `none` and italic, a background per kind with the watermark on top, the seal embedded once); the Top Margin and
side footnotes measured on a plain-title frame with long, wrapped titles, a subtitle and a `[c]` frame. Hover help,
catalog comments, the theme-editor inventory.

**F1 status (2026-11-23): built**, commits `950c8d52` (hooks) and `e513ef34` (tests, fixture, fragment
`changes/feat-research-theme-hooks.md`). Verified: `tools/framework_regression.py` on the manual and its sibling deck
under `slidemage`, `grayscale` and the installed `uni-graz` (407 pages) — all identical to the baseline recorded before
the change (config and baseline in `C:\Users\ms\SlideMage\regression\research-theme\`); the new
`tests/test_research_hooks.py` (8 tests, `SLIDEMAGE_TEX_TESTS=1`) and the catalog/geometry/help/template tests —
109 passed. Not done in F1: the full suite; `sideimageframe` with a border (its image still runs to the page edge,
over the border) — left for when a slide needs it. Deviations from 5.6: `\quoteframe`, `\fullbleedframe` and
`[standout]` are kind `none` (no picture, no border) rather than an inset block. Pitfalls met: a LaTeX length is a
skip register, so `\leftskip=\len plus 1fil` drops the `plus` (use `\dimexpr\len\relax plus 1fil`); the base wraps
`\includegraphics` for alt texts, so backgrounds use `\SMOrigIncludegraphics`; `[standout]` belongs on `frame`, not
`standardframe` (on `standardframe` the Top Margin correction never settles). TeX code is written with the file
tools only: bash heredocs and sed in this environment collapse `\\` and can turn `\r` into a carriage return.

**F2 status (2026-11-23): built**, commit `aea96fe6` (WIP `7888b243` before it). `\titleframe[keys]` with
`\SMTitleframeStyle{box|plain}` and font hooks; `sectionframe` = `SMSectionframeBar` or `SMSectionframePlain`, picked
once after the template by `\let` (beamer finds a frame's end by expanding the end code of the environment around it,
so that code must hold a literal `\end{...}`; a run-time choice there swallowed the rest of the deck). The plain
divider's end code drops the line-end space (it pushed the centred last line half a space left). App side:
`alt_blocks.TITLEFRAME_RE` takes the `[...]`, `referenced_images()` lists the `logos` key's files, `prose_spans`
reads `oTT`, `latex_help` documents keys, `titlealign` and the plain styles. Verified: manual regression 407 pages
identical; `tests/test_research_hooks.py` 10 and `tests/test_titleframe_keys.py` 4 passed. The theme's test deck
(`work\testproject`) shows the title slide and a "Study 1" divider like the Word decks.

**F2. SlideMage: title-frame and divider styles** (5.4, 5.5). The same kind of tests; the old `\titleframe{…}{…}` calls
in the manual and the handbook stay byte-identical.

**T1. Theme `stefanpalan-research` 0.1** (after F1 and F2 are merged, or built against their branches). Make
`D:\Dropbox\repos\slidemage-theme-stefanpalan-research` a git repository (private,
`SlideMage/slidemage-theme-stefanpalan-research`) and decide where `work/` goes (packaging note, section 2).
`theme.toml`; `SlideMage_template_stefanpalan-research.tex` with the values of section 1: palette black / `#0070C0` /
`#C00000` / `#808080`; en-dash bullets in black; plain titles, left by default; text margins ≈ 18.3 pt; border 0.62 pt
black, insets 10.6 / 13.6 pt; footer box 13.6 pt, `none`, italic text; seal for kinds `title` and `section` centred
at 0.99 paper height, for kind `content` at ≈ 2.25 paper height centred on the top-left corner, opacity ≈ 0.07; layout
profile `fira` for now. `README.md` (private: the seal is the University's), `LICENSE`, `CHANGELOG.md`, `help.toml`,
`preview.png`.

**T2. Representative slide, then a sample deck — from the Waseda deck** (user, 2026-11-23: "use the Waseda deck, not
Cluj"). Source: `D:\uniCLOUD\#CurrentWork\IHS3 - Intervention\Presentations\2026-11-24_Lecture_Waseda_60min_EN.docx`
(only a .docx exists; a PDF was exported read-only through Word into the session scratchpad for the inventory —
export it again for the side-by-side, never next to the user's file). 120 pages, the same look as Cluj: title (p. 1,
78), paper titles (p. 7, 20, 36), outlines (5, 6, 19, 35, 62), centred and left titles, pictures with sources, text
boxes, regression tables, study dividers (81, 88, 105) and a divider without citation (97, "Prestudy"), an appendix
with links (80). (Blank pages 53, 79, 87 are a fluke of the Word file, user 2026-11-23: ignore them.) First one representative slide (Waseda p. 12: left title, bullets on two
levels, text boxes, plus inline and display maths with Greek letters), then the first 20 pages rebuilt and set side by
side with the Word PDF; the differences listed and fixed.

**F3. SlideMage: fonts in themes** (5.7). The spike first; then the package rules, `build_env`, previews, snapshots,
export and `docs/THEME_PACKAGE.md`. Tests: a test theme with a font in `fonts/` compiles, previews, snapshots and
exports with that font embedded; a `fonts/` without a licence is refused. Needed only if the chosen text font is not
Fira (T3); the trial profiles for the comparison can load fonts from a local folder before F3 exists.

**T3. Font comparison** (D2). Uncalibrated trial profiles, one per candidate text font, each with Uni Graz's maths
block; the representative slide rendered in each and shown side by side. Only the chosen one is calibrated
(`tools/calibrate_font_profile.py`) and becomes the theme's profile, with its fonts in `fonts/` (or `fira`, with no
fonts to ship).

**T4. Release** `v1.0.0` with `tools/make_theme_package.py` (`requires_slidemage` naming the version that will carry
F1–F3, once merged); until then installed by hand from the folder; check in the real app run from the branch
(template picker, previews, Present, a deck snapshot, Export LaTeX).

U1 (fonts for existing themes) is dropped: Fira stays the framework's default (C2), so uni-graz needs no fonts.

## 7. Decisions

**Answered (2026-11-22/23):**

- **D1: A**, framework hooks.
- **D2: free fonts** with full math and Greek, **shipped inside the theme**; several compared on a representative slide
  (T3). Once themes can carry fonts, the fonts go into the **existing themes as well**, where the licences allow it.
- **D3: a separate private theme, key `stefanpalan-research`** (repository
  `SlideMage/slidemage-theme-stefanpalan-research`, work folder `D:\Dropbox\repos\slidemage-theme-stefanpalan-research`).
- **D4: seal v4b4 "sharp"**, after two rounds of variants (section 2).
- **D5: the paper-title slide is built; no progress outline** (done by hand with `\textcolor`).
- **D6: footer content unchanged** (slide id and version stay); only its look changes.

**2026-11-23, second round:**

- **D2 revised: the research theme uses the same maths font as Uni Graz** (Latin Modern / Computer Modern through
  the `fira` profile's maths block); only the text font is compared (5.7, T3).
- **Example deck: Waseda, not Cluj** (T2).
- **C1 (frames touching the page edge):** not answered; taken as recommended in 5.6.
- **C2: Fira stays in the framework as the default; a theme carries fonts only if it deviates.** U1 dropped.
- **C3 (dark mode):** not answered; taken as recommended: none at first.
- **C4 (outlined text boxes): not now.** Deferred; slides draw them by hand meanwhile.
- **Branch policy:** everything on the separate branch `feat/research-theme-hooks`, the main app untouched (section 6).
- **Second-level bullets stay smaller**, as SlideMage's norm (user, 2026-11-23), not the same size as the first level
  as in the Word decks.
- **Font comparison (T3), 2026-11-23:** seven fonts on three slides (`.work/fonts/` in the theme repository), then the
  maths page in Avenir-Next-like fonts at the user's request: Nunito Sans (closest), Montserrat, Inter, with Carlito
  as the reference (Montserrat installed from MiKTeX; Nunito Sans is in the user's Windows fonts). Uncalibrated
  trials (`\setsansfont` after the template) need too many passes for latexmk's Top Margin loop; the PDFs are
  complete. Waiting for the user's pick.

The choices as asked:

- **C1 (F1) Frames that touch the page edge in a bordered theme:** as proposed in 5.6.
- **C2 Fonts for themes on SlideMage's own `fira` profile (uni-graz):** (a) the framework provides the fonts of its
  bundled profiles once; or (b) each such theme ships Fira in its own `fonts/`.
- **C3 (T1) Dark mode for the research theme:** none at first (the Word decks are light); a later mode would use a
  white seal.
- **C4 The outlined text boxes of the Word decks** (thin black outline, white fill, bold first line): (a) a framework
  block style `\SMBlockStyle{filled|outlined}`; or (b) slides draw them by hand.

## 8. Risks

- **A title bar without a logo:** several derived lengths assume a logo (5.1); hence the regression on long, wrapped
  titles, subtitles and `[c]` frames in F1, not just a single slide.
- **Fonts through kpathsea on MiKTeX:** not tried yet (the reason for the spike in F3). If neither (A) nor (B) works
  reliably, the fallback is the theme installer copying the fonts into a SlideMage-owned folder that is on the font path.
- **Text font vs. Computer Modern maths:** with a text font other than Fira, the maths keeps Uni Graz's Latin Modern;
  check that the two sit well together (x-height, weight) on the representative slide.
- **Transparency** (`opacity`) on every page: check printing and older PDF viewers. The fallback is the `grey07` seal
  drawn without opacity, which looks the same on a white page.
- **File size and preview time:** the seal is embedded once per PDF (5.3); previews draw the background on every slide.
