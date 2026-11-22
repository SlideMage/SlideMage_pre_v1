# Plan: a research-presentation theme (the look of the IHS3 talks)

Status: inventory done and plan drafted 2026-11-22. All decisions D1–D6 answered by 2026-11-23 (section 6). Seal:
v4b4 chosen (step 1 done). Theme key `stefanpalan-research`.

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
| Seal, title and divider pages | the whole seal, centred, page-high (591 pt of 595), very faint: darkest ink `#EEEEEE` (≈ 7 % black) | centred, `0.99\paperheight`, ≈ 7 % ink |
| Seal, content pages | only the lower-right quarter of the seal shows: a 299 × 297 px crop of it, scaled to 670 × 666 pt and pinned to the top-left corner. So the full seal would be ≈ 2.25 × the page height, its centre near the page's top-left corner | the same placement, as a clip of the full seal |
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

**Proposed "magic":** vectorize the seal. Trace the PNG to curves (potrace: smooth Bézier outlines, `alphamax` ≈ 1.2
for rounder corners, small speckles removed with `turdsize`), write it as a one-colour vector PDF, and draw it in
TikZ at any size with an `opacity` (≈ 0.07). That gives crisp, rounded shapes at every scale, a tiny file (tens of kB
instead of a 5 MB-per-deck raster), and the ink level is one number in the template. If the trace loses detail (the
lion, the book, the small lettering), the fallback is a 4 × Lanczos upscale with a light blur and the alpha rebuilt from
the result (a smooth 2900 px PNG). Needs: potrace (a small binary, or the `potracer` Python port) — see D4.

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
removed; v4b6 trued and soft. Waiting for the user's pick.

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
of git, or keep it in git but have the packing tool skip it — decide at step 8.

Both files are the University's: they go only into a **private** theme repository, like the Uni Graz logo
(`docs/THEME_PACKAGE.md`, "Private themes stay out of the catalogue").

## 3. What SlideMage can already do, and what it cannot

From `latex/SlideMage_setup.tex` (the hook catalog), `latex/beamerthemeSlideMage.sty` and `latex/SlideMage_base.tex`
(v0.17.40), and the Uni Graz theme (`slidemage-theme-uni-graz` 1.2.1):

Already settable by a template:

- palette and colour roles, colour modes (light/dark);
- `\SMBulletSymbol` (an en dash is the documented example), `\SMBulletColor`;
- footer box and text colour (`\SMFooterBoxColorDefault`, `\SMFooterTextColor`), footer box height, footer text size;
  a deck hides footer parts with `\SMFooterHide{id,deck}`;
- frame-title paddings, title-box and text colours; title-frame and section-frame box heights; text margins;
- a background template through beamer (the watermark feature uses `\setbeamertemplate{background}`).

Missing — the theme-editor plan already lists two of these as gaps ("Frame title weight, case and alignment", "Logo
placement", `docs/plans/theme-editor.md` §2 "Beyond the catalog"):

| Gap | Today | Needed |
|---|---|---|
| G1 Frame title without a box | the title is always a full-width `beamercolorbox` bar, with the logo at its right end | a title style "plain": no fill, no logo, own font size/weight, own top position |
| G2 Title alignment | always left | `left` / `center` as a deck default plus a per-frame key, e.g. `\begin{standardframe}[t,titlecenter]{Outline}` |
| G3 Page border | none | a rectangle with insets, line width, colour; on which frame kinds |
| G4 Background picture per frame kind | only the watermark (one template for all frames) | a picture (or any TikZ) per kind: title/section/divider frames vs content frames, with placement, scale, clip, opacity |
| G5 Footer under the border | the footer is a box of `\SMFooterBoxHeight` at the bottom; the left text is the deck's footer text, then "(slide id …)", then the number | a footer without box, italic, left text + number only, placed below the border; the box can go (`none`) |
| G6 Title frame content | `\titleframe{title}{subtitle}` in a coloured box | the Word title page layout (title, author, affiliation, venue) and the paper-title layout (authors with marks, affiliations, logo row, journal) without a box |
| G7 Divider frame | `sectionframe` = coloured bar + content | "Study n" + big title + citation, centred, full seal |
| G8 Outline with progress | nothing (beamer's `\tableofcontents` is not used in SlideMage) | optional: a list where item n is current, earlier ones gray |

## 4. Approach

Two ways to give the frame types this look:

- **A. Framework hooks (recommended).** Close gaps G1–G5 in SlideMage itself as new catalog hooks (each off by default,
  so every existing template renders byte-identical, proven with `tools/framework_regression.py`), then write the theme
  as values only. This follows the rule of `docs/plans/template-owned-layout-and-own-theme.md` ("The framework keeps
  the frame-type commands. Templates set the values those commands read … They never carry copies of the
  commands"), keeps previews, the automatic Top Margin, side footnotes and `\SMContentTopShift` consistent (they read
  those same hooks), and lets the theme editor offer the new hooks later. Decks keep `standardframe`, `titleframe`,
  `sectionframe`, … unchanged: switching the template switches the look, which is what "re-define the frame types we
  already use" asks for.
- **B. Theme-only.** The theme `\renewenvironment`s the frame types after `\input{SlideMage_base}`. Faster to start,
  but every framework change to those environments has to be copied by hand, and the layout code that measures the
  title bar (Top Margin, side footnotes, section-frame probes) would not know about the new title.

G6–G8 are content layouts rather than geometry. With A they become small framework additions too: `\titleframe` gets
optional keys (`author`, `affiliation`, `venue`, `logos`, `journal`) that a template's title style places, and
`sectionframe` gets a "plain" style that the theme selects. G8 (`\outlineframe`) is optional, see D5.

## 4a. Design notes from reading the code (2026-11-23; not yet folded into the steps below)

The user asked (2026-11-23) for the plan only, no implementation. These findings refine steps 2–6; the next session
should fold them into section 5 and then show the user the finished plan before building.

- **Frame options** (`beamerthemeSlideMage.sty` ~300): `\__SM_add_frame_key:nn{<key>}{<env>}` opens an environment for
  the frame and closes it with the frame. `standardframe[#1]{#2}` passes `#1` to beamer's frame (`\SMOpenFrame`,
  base ~1847, ~3396), so a key `titlealign=center` written as `\begin{standardframe}[t,titlealign=center]{Outline}`
  works with no new argument. Deck default: a catalog macro `\SMFrametitleAlign{left|center}`.
- **G1 plain title, smallest hook:** keep the title bar's *geometry* (the `beamercolorbox` of `SMSubsameline`,
  sty ~1195, and `SMNoInlineLogo`, ~1577) so the automatic Top Margin, `\SMContentTopAlign`/`\SMTitleBarBottomAlign`,
  the side-footnote strip and the section-frame probe all stay valid; only drop the fill (`\SMTitleBoxColor` =
  `none`) and the logo with its white patch and redraw (`\SMInstituteLogo`, `\SMInstituteLogoGraphic`, the frametitle
  hook, sty ~1244–1330). Needed: `\SMInstituteLogoPath` empty (or `\SMTitleLogo{none}`) must be legal — base ~909
  measures the logo with `\includegraphics` and `\SMApplyColorRoles` does `\colorlet{SMColorA}{\SMTitleBoxColor}`
  (sty ~220), both of which break on `none` today. The title's vertical place inside the border comes from the
  existing `\SMFrametitleTopPadding`; the title font is already `\large\bfseries` (≈ the Word decks' 12 pt).
  Centred alignment: symmetric left/right skips (with the logo column reserved on both sides when a logo exists).
- **G3 border + G5 footer, one idea:** make the border's bottom inset *equal* `\SMFooterBoxHeight` (derived, not a
  separate number) and set the footer box fill to `none`. Then the footer text sits in the strip under the border
  exactly like the Word decks, and footnotes, which are already placed above the footer box
  (`\SMFootnoteFooterGap`), stay inside the border with no new geometry. The footer box is a TikZ node
  `fill=\SMFooterBoxColor` (sty ~2231): `none` there is TikZ's own no-fill, but `\SMFooterBoxColorDefault` also goes
  through the role code (`\SM@rolehook{footer_fill}`, setup ~471), which needs a `none` case. Footer shape: add
  `\SMFooterTextFont` beside `\setbeamerfont{frame footer}{size=\SMFooterTextSize}` (base ~2289). Content unchanged (D6).
  Left/right/top insets and line width/colour are new catalog lengths; text margins (`\SMTextMarginLeft/Right`,
  measured Word value ≈ 18.3 pt) are already hooks.
- **G4 background layers:** beamer's `background` template is reset on **every** frame by the watermark code
  (`\BeforeBeginEnvironment{frame}`, sty ~380). Replace that with one template `SMLayers` that draws, in order:
  the picture for the frame's kind, the border (if on for that kind), the watermark (if on). Each frame type sets a
  kind (`content` default; `title` in `\titleframe`; `section` in `sectionframe`; `none` for `[standout]` and
  `\quoteframe`) in a global macro reset at the frame's end. API: `\SMSetBackground{<kind>}{<TikZ code>}` and a helper
  `\SMBackgroundPicture[height=..., at=..., shift=..., opacity=...]{file}` that clips to the page. Wrap it in
  `\SMArtifactBegin{/Type /Background}` like the title frame's box (tagged PDF). Embed the seal **once** per PDF
  (`\saveimageresource`/a saved box), and test that a 100-page deck grows by less than the seal's 263 kB.
  Dark mode: modes may change colours *and* the logo (theme-editor decision 6), so the seal file/opacity may be
  per mode (a white seal on the dark canvas).
- **Frames that touch the page edge** in a bordered theme (proposed defaults, confirm while building):
  `sideimageframe` image stops at the border's inside edge; `\quoteframe` box inset to the border; `[standout]`
  keeps a full-page fill (its own role `standout_fill`, already exists), no border; `highlightframe` in the plain
  style colours the title text with `SMHighlightColor` instead of a bar.
- **G6 `\titleframe`** (base ~4960) is `\newcommand{\titleframe}[2]`, `[plain,t]` (no footer, matching the Word title
  pages), with `\Huge\bfseries` and `\Large` hard-coded. Change to `\NewDocumentCommand{\titleframe}{O{} m m}`
  (old calls unchanged) with keys `author`, `affiliation`, `logos={a.pdf,b.png}`, `logoheight`, `venue` (also used
  for the journal line), and font hooks `\SMTitleframeTitleFont`/`SubtitleFont`/`AuthorFont`/`AffiliationFont`; a
  style `\SMTitleframeStyle{box|plain}`. Plain: no box/logo, centred title, subtitle, author (italic), affiliation
  (small), evenly spread logo row, venue near the bottom. The paper-title slide (Cluj p. 6) is the same command:
  superscripts and the underlined own name are written in the key text. D5: no progress outline.
- **G7 `sectionframe`** (base ~5462): `\SMSectionframeStyle{bar|plain}`; plain = centred big bold title, the body
  (citation) centred under it, footer kept, `section` background (full seal).
- **Fonts in themes (step 5a), what the code does today:** `themes.check_names` (themes.py ~139) allows only
  top-level files, `schemes/` and `OPTIONAL_DIRS`; add `fonts/` with `.otf`/`.ttf` only and a required licence file.
  Profiles load fonts **by file name** (`SlideMage_layout_fira.tex`: `\setsansfont{FiraSans-Light.otf}`), which
  luaotfload resolves through kpathsea, not TEXINPUTS (`compiler.build_env` ~677 only extends TEXINPUTS). Spike
  first, on MiKTeX and TeX Live: (A) the theme's `fonts/` on `OPENTYPEFONTS`/`TTFONTS` in `build_env`, or (B) the
  wrapper defines the theme's font folder and the profile uses fontspec `Path=`. Then: preview equivalence must
  accept the new env var/font folders and digest the font files (`preview_build.py` ~71/261/331 list the env keys it
  records); deck snapshots copy the fonts (`deck_snapshot.py`, `project.snapshot_compile_env`); Export LaTeX copies
  `fonts/` (`theme_export.py` ~131 copies `schemes/` today). Math fonts mean `unicode-math` in that profile
  (today: `no-math` + `\usefonttheme[onlymath]{serif}`) — only in the new profiles, never silently in `fira`.
  For the comparison, uncalibrated trial profiles are enough; calibrate (`tools/calibrate_font_profile.py`) only
  the chosen one. Existing themes (user, 2026-11-23): uni-graz uses the bundled `fira` profile, so either it ships
  Fira Sans/Mono in its own `fonts/` (same file names as the TeX distribution's: check that the metrics are
  identical, or the regression shows shifts) or the framework ships the fonts of its bundled profiles once for all
  themes — decide when building; the user's aim is that the fonts always stay available.
- **Catalog and editor:** every new name goes into `SlideMage_setup.tex`'s catalog with a comment, into the hover
  help, and into `docs/plans/theme-editor.md`'s inventory (it already lists "frame title alignment" and "logo
  placement" as gaps).

## 5. Steps

Two repositories: SlideMage (public, framework hooks, one minor release) and a new private theme repository.

**SlideMage (branch `feat/research-theme-hooks`, own PR, one minor version):**

1. **Seal preparation** (no code): trace the seal to `seal.pdf`, check it at 100 % and 400 % beside the PNG and the Word
   scan; fallback per section 2. Output goes to the theme repo only.
2. **G1 + G2, frame title style and alignment.** New catalog hooks, e.g. `\SMFrametitleStyle{bar|plain}`,
   `\SMFrametitleAlign{left|center}`, `\SMFrametitleSize`, plus the frame key `titlealign=left|center` (or
   `titlecenter`/`titleleft`), read by the `SMSubsameline` template and by every place that measures the title bar
   (Top Margin, `\SMContentTopShift`, side-footnote strip, sectionframe probe). Default `bar` + `left` = today.
3. **G3, page border.** `\SMPageBorder{on|off}`, `\SMPageBorderInset{Top,Bottom,Left,Right}`, `\SMPageBorderWidth`,
   `\SMPageBorderColor`, drawn in the background layer under everything; the text margins and the content bottom
   follow from the insets so nothing collides.
4. **G4, background per frame kind.** `\SMSetBackground{content|title|section}{<TikZ>}` with a helper
   `\SMBackgroundPicture[opacity=…,height=…,anchor=…,shift=…,clip]{file}`; it composes with the border and with the
   watermark (which keeps working).
5. **G5, footer.** `\SMFooterBoxColorDefault{none}` (no box drawn at all) and a footer font shape hook
   (`\SMFooterTextFont`). The content stays as it is (text, slide id and version, number; D6). Position: a baseline
   hook relative to the border's bottom.
5a. **Fonts inside a theme (D2).** Allow font files in a theme package (`fonts/`, OFL licence required), let a layout
   profile load them by path (fontspec `Path=` resolved on TEXINPUTS), and include them in deck snapshots and
   Export LaTeX like the scheme files. Then a layout profile per candidate font pair, calibrated with
   `tools/calibrate_font_profile.py`, for the comparison on the representative slide.
6. **G6 + G7, title and divider frame styles.** `\titleframe` optional keys and a plain style; `sectionframe` plain
   style. Defaults reproduce today's frames exactly.
7. **Tests + regression.** Unit tests for each hook (defaults change nothing, each value has an effect), the manual
   and the design handbook compiled under `slidemage` and `grayscale` and checked byte-identical with
   `tools/framework_regression.py`; hover help entries for the new names; `CHANGELOG` fragment; manual page for the
   hooks.

**Theme repository `SlideMage/slidemage-theme-stefanpalan-research` (private, like uni-graz):**

8. **Theme package**: `theme.toml`, `SlideMage_template_stefanpalan-research.tex` with the values of section 1 (palette black /
   `#0070C0` / `#C00000` / `#808080`, en-dash bullets, plain titles 12 pt bold, border, seal backgrounds, footer),
   `schemes/scheme_stefanpalan_research/seal.pdf`, `README.md` (private, the seal is the University's), `LICENSE`, `CHANGELOG.md`,
   `help.toml` for any theme-only commands, `preview.png`.
9. **Sample deck**: the first 20 pages of the Cluj keynote rebuilt as SlideMage slides (title, paper title, outline,
   left/centred content, picture + source, text boxes, study divider, regression table, references), compiled and
   put side by side with the Word PDF; differences listed and fixed.
10. **Release** `v1.0.0` with `tools/make_theme_package.py`, install from GitHub, check in the real app (template
    picker, previews, Present).

## 6. Decisions for the user

**Answers (2026-11-22):**

- **D1: A**, framework hooks.
- **D2: free fonts** that have the full range of math and Greek symbols and can be **embedded in the theme** (shipped
  inside the theme package, not installed separately). Once a representative slide exists, the user wants to see and
  compare several options. Candidates (each a text family with a matching OpenType math font): Fira Sans + Fira Math
  (SlideMage's default); Lato + Lete Sans Math; Noto Sans + Noto Sans Math; IBM Plex Sans + IBM Plex Math; Source
  Sans 3 + a sans math font; Libertinus Sans + Libertinus Math; NewComputerModern Sans + NewCM Sans Math. Shipping
  font files in a theme is not allowed by `docs/THEME_PACKAGE.md` today ("Nothing else"): a framework step must allow
  font files (`.otf`/`.ttf` under e.g. `fonts/`, with their OFL licence) and let the layout profile load them by path.
  **(2026-11-23)** Once themes can carry fonts, add the fonts to the **existing themes as well** (uni-graz, and any
  other theme package), so the fonts always stay available, as long as their licences allow it (OFL/Apache: yes,
  with the licence text in the package; check each font).
- **D3: a separate private theme, key `stefanpalan-research`** (2026-11-23; repository
  `SlideMage/slidemage-theme-stefanpalan-research`, work folder `D:\Dropbox\repos\slidemage-theme-stefanpalan-research`).
- **D4: spend real effort on the seal** (it is used a lot); try several versions; installing tools is fine.
  **(2026-11-23) v4b chosen as the base**; a second round of variants of v4b requested.
- **D5 (2026-11-23): build the paper-title frame (G6, with authors, affiliations, logos, journal line) in the first
  release; no progress outline (G8)** — the coloured outline is done by hand with `\textcolor`.
- **D6: keep the footer content as it is** (the slide version stays; the left text is configurable already). Only the
  footer's look changes: no visible box, placed under the border.

The questions as first asked:

- **D1 Approach**: A (framework hooks, recommended) or B (theme-only overrides)?
- **D2 Font**: Calibri, as in the Word decks (Windows only, not redistributable: a new layout profile
  `SlideMage_layout_calibri.tex`, calibrated with `tools/calibrate_font_profile.py`), Carlito (free, metric-compatible
  with Calibri, would need installing), or keep Fira Sans (SlideMage's default, no profile work)?
- **D3 Theme key and relation to uni-graz**: a separate private theme (e.g. `uni-graz-research`) next to `uni-graz`, or
  this look as part of the uni-graz theme? A colour mode cannot carry it (modes are colours and logo only), so the
  latter would mean switching between title styles inside one template — the separate theme is simpler.
- **D4 Seal**: may I install potrace (or the `potracer` Python package) for the trace, and is the "rounder, softer"
  look of the Word scan what you want, or a crisp trace of your PNG?
- **D5 Scope**: include the paper-title frame (G6 with logos and affiliations) and the progress outline (G8) in the
  first release, or start with title, divider, content and footer?
- **D6 Footer text**: the decks put "*Paper title (Author list, own name underlined)*" in the footer. Take it from the
  deck's existing footer text field as written, or add author/affiliation fields?
