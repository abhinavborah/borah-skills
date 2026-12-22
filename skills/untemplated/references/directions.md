# Directions

Seven optional starting points. Each keeps the core grammar and adds one idea and one signature move. Offer them by their one line; read the full entry only for the chosen one. A direction can be mixed (`combining.md`) or set aside. Values are defaults, not rules.

| Direction | One line |
|---|---|
| Atlas | One strong picture as a plate; each word belongs to a part; ask about a part and a lens, a leader line and a box answer together |
| Cloud | One 3D scan drawn as a field of single points; attention adds points under the pointer |
| Corridor | A true data set drawn mark by mark in one-point perspective; a word splits where the data splits it |
| Frames | A contact sheet of the subject's own pictures beside a tall title; one gate turns one frame true while a subtitle line speaks for it |
| Sheet | Each screen is one portrait poster in two inks; a ring opens on a picture and shows its true colour |
| Sigil sheet | One heavy word, dithered screenshots, and an ink mark computed from each title that grows and dries |
| Teardown | One real object, printed large, fills the sheet; one box works as a labelled loupe on its parts |

## Atlas

- **Idea.** A page set as one plate: a strong picture printed through a coarse 1-bit dither, a heavy condensed title standing behind it, each navigation word tied to one part of the picture. At rest only picture, title and words; no frame requested.
- **Signature move.** Ask about a part (pointer, focus, tap, scroll band) and three answer together, one of each: the print resolves inside one lens with a dissolve edge, one accent hairline grows from the word to the part and ends in a dot, and one tracking box frames what a click would follow, with a short readout of real file data.
- **Fits.** Few sections that map to parts of one picture with clear parts and space around them; a quiet, print-like voice.
- **Does not fit.** Many sections, a deep menu, a dense index on screen one, pictures without distinct parts, a brand that needs colour beyond ground, ink and one accent.
- **Parameters.** Tokens per mode (`--paper`, `--ink`, `--accent`, `--dim`, `--name`, `--gain`, `--hair`, `--box`); plate aspect; cells; tone and fade per mode; hit radius; lens radius (120 px, 30 percent of short side, 3.5 percent of viewport); springs; hold and stay; box padding; band at 40 percent; sheet breakpoint (1,000 px or aspect 1.3); word anchors per layout.

## Cloud

- **Idea.** One scanned object drawn as up to 300,000 points in raw WebGL2 on a flat ground, a heavy wide grotesk for the title, a pixel mono for everything small. Tone is the density of points, never grey fill, on every picture.
- **Signature move.** The torch: under the pointer the cloud gains points (never loses) inside a small circle; on a photo the same gesture opens a hole in the point dither to the true colour.
- **Fits.** One strong 3D object (a scan made by the subject or a public-domain scan), little copy, a GPU-capable visitor.
- **Does not fit.** Text-heavy pages, many images per screen, a reader who needs the whole photo, flat objects with no light and shade.
- **Parameters.** Three colour tokens per mode plus a quiet and an accent-text token; title face, size clamp, tracking; mono at its grid (11 px); stage sizes per layout; breakpoint 900 px; point budget per stage and chunk sizes; key, fill, floor and light-mode rim weight; torch thresholds; radius and viewport share (0.04); clearing ellipse under the title; dither gain and gamma per asset and mode; poster image per layout and mode, shown first.

## Corridor

- **Idea.** A dark-first first screen: a dotted corridor in one-point perspective on a 2D canvas, every mark a fact from a true data set. Large display words above; results shown as rows of floor marks; a figure under a 1-bit dither.
- **Signature move.** Point at a word and it is cut where the data cuts it (for a tokenizer, its token boundaries); the pieces part, the id of the piece under the pointer appears, and dotted leaders run down to the marks they stand for.
- **Fits.** A subject that owns a true, structured data set (a vocabulary, a log, a model) and wants one quiet, exact interaction.
- **Does not fit.** Content with no underlying data, many images, a brand that needs colour; it redraws on resize, so one hero, not a feed.
- **Parameters.** The data file and the mapping of each field to a mark property, with a build check against the source; `cols`, `ceil`, vanishing point share, row depth, path half-width, floor width share, fog curve; per-mode gains for hairlines, marks and threads; a `destination-out` cut under type so no line crosses text. Cut words with clipped full copies so complex-script shaping stays intact.

## Frames

- **Idea.** One roll of the subject's own pictures, cut to 16:9 details and printed as a 1-bit dither on a three by three contact sheet in date order, with the title set as tall as the sheet beside it. One sentence on screen at a time, where a film subtitle sits.
- **Signature move.** One gate (four corner ticks and a hairline) for the page. The frame in the gate turns true, its print breaking away cell by cell from where the pointer came in, and the subtitle changes to the subject's line for that frame. Picture and sentence change and return together.
- **Fits.** Eight or more real pictures, each with one large shape that survives a coarse print, and a short true sentence for each.
- **Does not fit.** One hero picture, pictures that must be seen large (the 5 percent rule caps a frame near 3 percent of the screen), white-ground figures (they resolve as bright rectangles), lines over 12 words.
- **Constraints.** One ground, one ink, one accent per mode; no colour in pictures at rest; frames have no border, caption or number; no film costume (no sprocket holes or edge markings).
- **Parameters.** Tokens per mode; grid 3 columns, gap, margin, column gap (28 px); frame share cap; cell per breakpoint and DPR cap; threshold scale (0.93), blur offset (2.6 levels), reveal edge (0.55); springs and holds; gate tick length, thickness, hairline share, pads (3 and 7 px); tap hold 3,200 ms; band 0.4; subtitle sizes and a 12-word cap; breakpoints 700 and 900 px.

## Sheet

- **Idea.** Each screen is one portrait sheet; wide screens show sheets side by side on a wall. Each sheet has one ground and two inks: one carries every word and hairline, the other carries the picture only. No accent colour.
- **Signature move.** At rest nothing marks a picture. When pointer, finger or focus enters it, a hairline ring opens and the print resolves inside the ring into the true photo in its true colours, the only colour on the page.
- **Fits.** Few strong photos, short copy, one or two display words per sheet, each item a poster.
- **Does not fit.** Long lists, dense text, many items per screen, dark screenshots (they print as a block), long names in the tall voice.
- **Parameters.** Six colour tokens per mode; grain blend and opacity; cell; per picture position, tone, sharpness, fade; ring budgets and overshoot; springs and holds; phone breakpoint; structure positions in container query units (`cqh`); one variable grotesk with its width axis pushed to both ends for two display voices.

## Sigil sheet

- **Idea.** A poster on one flat ground: one heavy lower-case word, the subject's screenshots printed as a 1-bit dither in one ink, and one tall mark computed from the letters of a title, rendered as rough ink, never a vector outline.
- **Signature move.** Machine type against hand ink. Each title owns a mark that grows in ink beside it while the title is in use and dries away when it is not, from one density field with grain, pooled joints and broken hairlines.
- **Fits.** Few, short titles, the subject's own images, a taste for loud posters.
- **Does not fit.** Long running text, many items per screen, titles of 30 or more letters (the mark becomes texture), a brand that needs a calm or neutral ground.
- **Parameters.** Letter-to-limb mapping and angle range (28 to 152 degrees); blade rule and its minimum word length; detail; width weight; per ground hair, spread and grain; wander; dither cell, tone per image and mode, polarity, radius caps.

## Teardown

- **Idea.** Each sheet holds one real object the subject owns or built, cut out and printed as a 1-bit ordered dither in one ink on one ground, so large it runs off the sheet. The words stand beside it in one small block. Nothing boxed, coloured or moving at rest.
- **Signature move.** One box for the page snaps to a named part of the object and works as a loupe: inside it the print refines in three steps, dissolves into the true photo, and enlarges a small part until one line of its detail can be read; a tag on the box names the part in the subject's own words.
- **Fits.** One object with fine, legible detail, a source picture about 2,000 px or more on the long side, a short true phrase for each part.
- **Does not fit.** A page without one hero object, a low-resolution source, a text-led page, a design that must show the whole picture in colour.
- **Constraints.** One object per sheet and the object is the sheet: larger than the room for it, running off at least one edge. No frame, card or scene around it.
- **Parameters.** Per mode ground, ink, accent, hairline alpha and two cell colours; cell, lift and minimum height per breakpoint; crossing-speed threshold; nearest-part radii (110 px pointer, 80 px tap); free loupe size, enlargement and keep zone (30 px); hold, touch stay, band position (0.4) and window (0.06); four spring pairs; dissolve thresholds (0.05 to 0.14, 0.20 to 0.30, 0.30 to 0.9); tone triplet per object and mode; tag cap (25 characters, 4 words); breakpoints 720 and 959 px; parts as fractional rectangles on the figure.
