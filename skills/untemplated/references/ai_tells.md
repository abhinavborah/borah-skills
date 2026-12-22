# Patterns to avoid

The rules are in floor.md, with ids F1 to F39. This file keeps only what floor.md does not hold: the measurements behind some of its limits, and two tests that need more than one line.

## Measured on reference sites

A review of reference sites measured these patterns. They are the evidence for the motion and first-screen rules.

| Pattern | Measured | Rule |
|---|---|---|
| A pointer field across the whole page | 5.6 to 14.3 percent of the viewport changed, no target | F28 |
| A hover that changes a large part of the screen and stays changed | 33.4 percent changed, still changed 2.5 s after the pointer left | F28 |
| An entry gate ("click to enter") | content behind a click | F31 |
| A long loader | 6 of 85 sites still on a loader when captured | F31 |
| A dense first screen with tickers, counters and a moving field | 309 words, 15 percent ambient change | F3, F27 |

Effects that read as local stayed inside one component, changed 6.3 percent of the viewport or less, and left nothing behind 1.5 s after the pointer left. The share alone does not separate local from busy effects. Staying inside one component and returning to rest does.

## The costume test

A page that dresses as its medium is a costume (F18): an old book, a film strip with sprocket holes, a retro terminal, an engraving pastiche, a sci-fi HUD. Borrow one technique from a medium, such as a contact sheet, an ordered dither or a plate with leaders, and never its dress. Test: remove the subject's content. If what is left still says "film" or "old book", it is a costume.

## The texture swap

The same layout with a new texture is not a new direction. Examples: dithered photos swapped for glyphs, or a new palette on the same grid. A new direction changes the idea: what leads, what answers the visitor, and how the page rests.
