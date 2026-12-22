# The core grammar, by topic

The rules in SKILL.md with their numbers and techniques. Values come from built and measured pages; a value marked "guess" was not measured.

## Raster: real pictures under a print

- **Print.** 8 x 8 Bayer ordered dither, 1 bit, ink on ground. Tone: luma (0.299, 0.587, 0.114), then `smoothstep(0.04, 0.92, l)`, then a per-picture tone (gain, gamma, or invert). Dark screenshots print as almost solid ink: give each picture its own tone, and a second tone per mode.
- **Cell.** 2 to 3 CSS px. Cap the canvas backing store at 2x.
- **Reveal.** Inside the local answer the print turns into the true picture. Soft edge: mask `1 - smoothstep(r - f, r, d)` with feather `f` = 45 percent of the radius. Dissolve edge: `step(t, m * 1.02)` with the cell's Bayer threshold `t`, so the edge breaks along the cells. The dissolve reads as part of the print; the soft edge reads as a spotlight.
- **Routes**, in order of preference:

| Route | Use | Edge |
|---|---|---|
| WebGL2, one shared context | main path; any video; dissolve edge | soft or dissolve |
| Canvas 2D | fallback; enough for stills | soft |
| Prebuilt 1-bit PNG under a `mask-image` hole | script off or failing | soft |

- Render the active tile in one offscreen WebGL context and copy it into the tile's 2D canvas: pages hit a limit on live WebGL contexts.
- Never run a live CSS filter dither over video (15 frames per second on a phone profile).
- Fallbacks never hide content: no WebGL2, draw in 2D; no canvas, plain `img`; no `mask-image`, the whole print fades on hover.
- Nothing runs at rest. Upload video as a texture only while its reveal is open.
- A mask URL must be same-origin or served with CORS.
- A picture is printed only if it is the subject's own, or public domain or CC0 with source and license recorded.

## Type

- At most two text faces that differ at a glance, such as a serif and a grotesk. A mono (or pixel) face for labels or data may be a third face, and one more only for a script the others do not cover (floor F20).
- A name or title is one family. Contrast inside it from size, weight or width only.
- **Large type over a picture, without a stroke.** Measured on a line engraving and a tonal photo (share of letter-edge tiles at 3:1 or better):
  - Work in every capture: solid plate (hides 10 to 22 percent of the picture), clearing mask (changes 2 to 14 percent, no hard edge), backdrop dim (reads as a panel), tone budget (picture stays visible at lower contrast).
  - Fail: nothing on a tonal photo (40 to 76 percent), difference blend (shifts colour), depth effects, placement alone on a phone.
  - Order of use: placement on desktop; a heavy weight (800 to 900) or a dense bitmap face; a clearing mask where the type crosses a tonal picture and on the phone; tone budget if the picture must stay visible; solid plate for small labels only.
  - A letter-shaped halo in the ground colour still reads as an outline. Guess: under weight 600, use plate, clearing mask or tone budget even on line art.
- Pixel faces only at whole multiples of their grid (Departure Mono at 11 or 22 px).
- Hairline faces never over a tonal picture, never under 20 px.
- Variable fonts ship only the axes in use. Subset when the text is fixed.
- License: SIL OFL faces may be self-hosted, subset and converted, with the license file beside them. Demo and personal-use files stay out of the page and out of git. Licenses that forbid subsetting, conversion or public repositories (for example Fontshare's) rule a face out of a public static site.

## Colour

- Tokens per mode: `--ground`, `--ink`, `--dim`, `--accent`, plus the two raster colours (`--hi`, `--lo`) and a hairline alpha. All colour comes from tokens; canvases read them from the stylesheet before they draw.
- At most one accent per mode. It belongs to the answer (the box, the leader, the subtitle), not to rest.
- A two-ink system (one ink for words, one for pictures, no accent) is a valid choice; then the true colour of a revealed picture is the only colour on the page.

## Motion

- Model `x'' = -k (x - target) - c x'`, mass 1. Damping ratio `zeta = c / (2 sqrt(k))`. Semi-implicit Euler, 4 ms substep, dt clamped to 0.064 s; settled within 0.1 percent.
- One spring cannot be lively out and calm back. Use two, switched when the pointer leaves:

| Use | Out: k, c | zeta, overshoot, 90 percent at | Back: k, c | zeta, overshoot, 90 percent at | Hold |
|---|---|---|---|---|---|
| Small moves: box, lift, label | 210, 17 | 0.59, 10%, 160 ms | 60, 15.5 | 1.00, 0%, 503 ms | 0 |
| Reveal radius | 170, 15 | 0.58, 11%, 175 ms | 28, 11 | 1.04, 0%, 774 ms | 120 ms |
| Reveal centre following the pointer | 420, 38 | 0.93 | same | same | none |
| Avoid: quick bounce back | 300, 10 | 0.29, 39%, 102 ms | same | same | 0 |

- Bounds: out overshoot at most about 10 percent; no overshoot back; 90 percent home in 0.5 to 0.8 s; all settled within 2 s. The pointer follower is near critical on purpose: a wobbly follower is the busy cursor.
- **CSS route.** Sample a spring at 40 points into a `linear()` easing. Way-back transition on the base rule, way-out on `:hover`. Use it for one-shot changes between two states. Use a JS spring when the target can move mid flight (an interrupted CSS transition restarts from standstill).
- **One frame loop.** Every spring shares one `requestAnimationFrame` loop that stops when every spring has settled. A library with its own idle loop (some scroll libraries keep one) breaks "still at rest": load it only when its motion is on, and say so if it stays.
- **Reduced motion.** No springs, no travel, no scroll-linked motion. The picture crossfades print to true in 180 ms and back; the box appears on its target with a 120 ms fade.

## Interaction: one local answer

- Clip the effect to its component. One live effect at a time. Radius 120 px, at most 30 percent of the component's short side (this keeps a phone inside the budget). No trail.
- Changed share: at most 5 percent of the viewport at any moment. Measured references: effects that read as local stayed inside one component, changed 6.3 percent or less and left nothing 1.5 s after the pointer left; busy ones followed the pointer everywhere (5.6 to 14.3 percent) or changed a third of the screen and stayed changed (33.4 percent). Staying inside one component and returning to rest separate the groups, not the share alone.
- **One tracking box for the page**, absent at rest (opacity 0, zero size).
  - Targets carry `data-track`. One `pointerover` listener calls `closest('[data-track]')`. A picture's rectangle is `getBoundingClientRect()`; a headline's is the union of `Range.getClientRects()`, plus 7 px each side, so the box hugs the words.
  - The box lives in page coordinates (`position: absolute`), so it scrolls with the page; measure again on resize.
  - First target: starts as a 12 px square at the pointer and springs open. Between targets the same box travels: x, y, width, height as four out-springs. On leave: 160 ms hold, then it shrinks 6 percent and fades over 400 ms on the back-spring. Opacity changes at a linear rate, never springy.
  - It shows four corner ticks, a hairline at about 28 percent opacity, and one line of mono text read from the element (file name and size, date, kind), never invented. Flip the line above the box when there is no room below.
  - Keyboard: `focusin` sends the same box; it is the focus mark for tracked targets.
- A picture that is also a link must not let the reveal eat the first tap: the picture reveals and a separate title link navigates.

## Layout

- One idea per screen. The first screen is the idea and at most 25 words on the seven home-page presets (the floor limit for every page is 60, F3); everything else is below or behind an answer.
- No dead regions: an empty half of the first screen is unfinished, not calm. Space is for the one picture or object to run large, often off an edge.
- Nothing boxed at rest: no cards, borders, outlines or shadows around items. Hairline rules between text blocks are fine.
- No numbered eyebrows, `1 / 4` counters, scroll cues or corner numbers.

## Phone

- Designed at 390 x 844 as its own layout. First phone screen, four things: the name or title, one line, one real picture under the print (full width, its lower edge cut by the screen, which says there is more without a cue), three navigation words.
- Hover code behind `@media (hover: hover) and (pointer: fine)` and `pointerType` in script. Ignore `pointerenter` from touch; read a tap on `pointerup` and block nothing, so scrolling always works.
- Touch replacements: tap opens the answer under the finger and closes it after 2.2 s; or a scroll band (30 to 50 percent of the screen height) gives the answer to the item crossing it. Scroll-driven answers are off with reduced motion.
- No sideways scroll in any state; smallest text 11 px; titles readable without the reveal.

## Modes

- A small inline script in `head`, before the stylesheet, sets `data-mode` on `html`: the stored choice wins, else `prefers-color-scheme`. Colours are tokens on that attribute. With script off, a media query still gives the right ground and ink.
- One switch, a small drawn mark (inline SVG in the page's own line weight, no emoji, no icon font), not boxed at rest, `aria-pressed` set. Make clear whether the mark shows the mode in use or the mode it switches to.
- The second mode is a design: dither gain, picture tones, accent, dim and hairline chosen again for the other ground. Both modes pass every check.
