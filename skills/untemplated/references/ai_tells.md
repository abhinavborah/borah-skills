# Patterns to avoid

Each pattern with what to do instead. "Measured" items come from a review of reference sites; "rejected" items were turned down in design reviews of built pages; "common" items are frequent defaults of generated pages (a judgement, not measured).

## Motion and interaction

| Pattern | Source | Instead |
|---|---|---|
| A pointer field across the whole page (5.6 to 14.3 percent changed) | measured | clip the effect to one component |
| A hover that changes a third of the screen and stays changed (33.4 percent, still changed 2.5 s later) | measured | at most 5 percent, back at rest within 2 s |
| An entry gate ("click to enter") | measured | content on the first paint |
| A long loader (6 of 85 sites still on a loader when captured) | measured | no loader; poster first, live later |
| A dense first screen with tickers, counters and a moving field (309 words, 15 percent ambient change) | measured | at most 25 words, still at rest |
| A busy cursor, physics toys, a wobbly follower | rejected | near-critical follower, or none |
| A loop that never stops (a play head, a marquee, a breathing glow) | common | zero frames at rest |
| A bounce on the way back | rejected | critically damped return |

## Surface

| Pattern | Source | Instead |
|---|---|---|
| Boxes at rest: static tracking boxes, rings at rest, cards with borders or shadows | rejected | one box, only on interaction |
| A grid of equal rounded cards with drop shadows | common | one item leads; items as rows or as prints |
| A gradient blob, a purple-to-blue hero, glass on everything, a centred headline over a dark mesh | common | ground, ink, one accent |
| Inter on slate, or a serif quote beside a mono nav with nothing else | common | faces chosen for the subject, one display and one mono |
| Stroke, outline, halo or glow on large type over a picture | rejected | placement, heavy weight, clearing mask or tone budget |
| A name split across two families | rejected | one family; contrast by size, weight or width |
| The same layout with dithered photos swapped for glyphs | rejected | a different idea, not a different texture |
| An empty half of the first screen | common | let the one picture or object run large |

## Copy and data

| Pattern | Source | Instead |
|---|---|---|
| Lorem ipsum, invented sentences, a role line nobody wrote | rejected | `TODO(owner): ...`, visible |
| Fake numbers, fake system messages, fake status lines | rejected | data read from the element or the content |
| Decorative barcodes, corner numbers, micro-type as texture | rejected | nothing |
| Numbered eyebrows (`01 /`), `1 / 4` counters, scroll cues | rejected | nothing |
| The four-point sparkle star, a letter in a coloured square as a logo | rejected | no mark, or the subject's own |
| A stand-in picture for an item with no media | rejected | a text row |
| Hand-drawn "AI-looking" vector marks | rejected | marks computed from real data, rendered as print or ink |

## Costume

A page that reads as an old book, a film strip with sprocket holes, a retro terminal, an engraving pastiche or a sci-fi HUD is a costume. Borrow one technique from a medium (a contact sheet, an ordered dither, a plate with leaders), never its dress. Test: remove the subject's content; if what is left still says "film" or "old book", it is a costume.
