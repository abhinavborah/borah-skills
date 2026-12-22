# Checks

Two kinds of check apply to every page. The layout checker measures six things (L1 to L6) and gives a pass or a fail. The review checks below it need a person, or a custom script, to look.

## Run the layout checker

```
node scripts/check_layout.mjs <url-or-file> [--widths 1440,390] [--words 60] [--scheme light|dark|both] [--json]
node scripts/check_layout.mjs --self-test
```

- The target is a URL (`http://`, `https://`, `file://`) or a local HTML file.
- Default widths are 1440 (900 tall) and 390 (844 tall, phone with touch). Add 1920 to see wide screens: `--widths 1440,1920,390`.
- `--words N` sets the L6 word limit (default 60). The seven home-page presets use `--words 25`.
- `--scheme light|dark|both` sets the colour scheme the page loads in, through `prefers-color-scheme` (default both). L5 runs in each scheme. The other ids run once, in the first scheme: light for `both`. Each finding names its scheme.
- The page loads with reduced motion. The checker waits for load and fonts, then measures at the top of the page. It never changes the page.
- Exit 0: all pass. Exit 1: one or more findings. Exit 2: a usage error, a page that does not load, or no browser.
- Playwright comes from the environment. The script looks in `PW_DIR` (a `node_modules` folder that holds `playwright` or `playwright-core`), then in `NODE_PATH` and parent `node_modules` folders. It adds no dependency. It starts the bundled Chromium, or the installed Chrome when there is none.
- `--self-test` runs every file in `scripts/fixtures/`. Each fixture names the ids it must fire in `<meta name="expect" content="...">`, and may set the L6 limit in `<meta name="words" content="25">`. Both schemes run. `good.html` and `centred_column.html` must fire none. `narrow.html` must fire L1 and L2. Each other fixture fires only its own id.

## The ids

Content width is the content box of `main`, or of `body` when there is no `main`.

| Id | Fails when | Limit | How it measures |
|---|---|---|---|
| L1 | a block in a section is narrower than its siblings | 2 px | From `main` down 4 levels, compares blocks stacked in one parent. A block fires when its box is more than 2 px narrower than the widest sibling box, and its visible edge is more than 2 px narrower than the widest sibling content box. The visible edge is the border box of a painted block (background, border or shadow), else the content box. The edge must show: the block is painted, or its text wraps to two lines or more. |
| L2 | side-by-side columns in one row end apart | 8 px | A row is two or more block children of one parent, side by side, with visible tops within 8 px. Each is at least 80 x 40 px, and one is a painted panel. A painted member ends at its box. An unpainted one ends at its lowest visible content. |
| L3 | the page scrolls sideways at any width | 0 px | Document `scrollWidth` over `clientWidth`. The selector names the element that reaches furthest right outside a clipping box. |
| L4 | an uneven empty band at the side, at 1440 and wider | 15% of the viewport, and 10% of the viewport wider than the other side | The page is cut into lines 16 px tall. Each line takes its left and right edges from the content boxes that cross it: the block that holds each visible text, painted boxes, pictures and controls, and rows (a flex row or a grid of two or more columns). Boxes as wide as the viewport and wrappers with no text and no paint set no edge. It fires when uneven lines are a quarter or more of the lines with content, or half or more of those in the first screen. So a nav link at the far edge evens only the header lines. A centred column passes. A column pinned to one side fails. |
| L5 | body text contrast is low | 4.5:1, or 3:1 at 24 px or 18.66 px bold | Computed text colour over the nearest opaque background, composited through partly transparent layers, white under the root. Text with a background image or gradient behind it is skipped and counted. |
| L6 | the first screen holds too many words, or no picture | 60 words (`--words`). 1 picture | Words in text nodes whose box starts in the first viewport, navigation included. Letters split into touching spans count as one word. A picture is an img, svg, video, canvas, picture, object, embed or background image of at least 80 x 80 px in view. A product picture built from HTML counts as a picture when its subtree is `inert`, `aria-hidden="true"` or `role="img"`. Its text is not counted. |

Checks run at every width, except L4, which runs at 1440 and wider.

## Read a finding

Text output prints one line per finding: id, width, scheme, selector, measured value, limit. `--json` prints `{target, widths, schemes, words, findings, l5_skipped}`. Each finding is `{id, width, scheme, selector, measured, limit}`.

- L1: measured is the visible width of the narrow block. Limit is the width it must reach.
- L2: measured is the gap between the highest and lowest column bottom. The selector is the row's parent.
- L3: measured is the document scroll width. Limit is the viewport width.
- L4: measured is the widest empty band on an uneven line. Limit is the larger of the two thresholds on that line.
- L5: measured is the contrast ratio. The selector is the element that holds the text.
- L6: measured is the word count (limit 60 or `--words`), or 0 pictures (limit 1).
- `l5_skipped` and the last text line give, per scheme and width, how many text elements sat over an image. Check those by eye.

Look at the page before you fix a finding. If the measured number and the eye disagree, report it as a checker problem with the selector and a screenshot.

## Known limits

- The checker chooses fewer false positives over full coverage. Headings never fire L1. A narrow block with one short line of plain text does not fire L1. A plain text column beside another plain text column does not fire L2.
- A flex row or a grid with two or more columns is a row. L1 does not compare its children. L2 checks them.
- L1 fires on a breakout figure in long prose, and on a block centred with a max width below wider siblings. Both are edge mismatches by this rule. Keep them only on purpose, and say so in the report.
- L2 ignores sticky members and fixed descendants, such as an app sidebar.
- L3 misses overflow that `overflow-x: hidden` on `html` or `body` hides. The content is still cut off: look at the right edge on the phone.
- L5 does not see partial opacity on an ancestor, text over a positioned picture or video, or text in a canvas. Colours are read as 8-bit sRGB, so a ratio within 0.02 of the limit can move by one step.
- L4 takes the edge from a painted page frame narrower than the viewport on every line it crosses, so content pinned to one side inside that frame passes. Look at the screenshot.
- L6 counts a text node when its box starts above the fold, so a paragraph that crosses the fold counts whole. An HTML product picture without `inert`, `aria-hidden` or `role="img"` counts as words. A live HTML product demo cannot be inert, so L6 counts its text as words. Say so in the report and give the count without the demo.
- L6 accepts any picture of 80 x 80 px or more, so a decorative SVG passes. F3 asks for a real picture of the product or subject: check it in review (see Picture is real).
- Scrollbars are not forced. Headless Chrome hides them, so widths match a touch screen or overlay bars, not always-on 15 px bars. Check classic scrollbars by hand when a layout is within 15 px of a break.
- With `--scheme both`, the layout ids L1 to L4 and L6 run only in light. A dark mode that changes layout needs a run with `--scheme dark`.

## Review checks

These need a person or a custom script. Use headless Chrome with reduced motion first, then motion on. Desktop 1440 x 900, then phone 390 x 844 with touch. Dark, then light.

| Check | Limit | How |
|---|---|---|
| Smallest text | 11 px | smallest computed font size of visible text on the phone |
| Idle frames | 0 in 2 s | wrap `requestAnimationFrame` in an init script and count distinct frame timestamps, not callbacks. Pointer outside the window, 2 s after load, both motion settings. Also list `document.getAnimations()` still running: a CSS loop is motion at rest too |
| Changed share | 5 percent | screenshot at rest, then during the effect. A pixel counts when its grey differs by more than 24 of 255. Cut the scrollbar strip out first |
| Time to rest | 2 s | from pointer leave (or the end of a tap) to the last changed frame |
| Boxed at rest | 0 | for the seven home-page presets (Atlas, Cloud, Corridor, Frames, Sheet, Sigil sheet, Teardown): links, buttons, pictures and items have no border on 3 or more sides, no outline and no box shadow at rest. Ink on paper allows its named control and sheet shadows (`--shadow-control`, `--shadow-sheet`), as its preset says |
| Modes | right first frame | sample the ground on the first frame for system dark and light, with and without a stored choice. The stored choice wins after a reload. A later system change does not override it |
| Reduced motion | no travel | no transform change on scroll or hover. No animation or transition over 300 ms |
| Painted | ink and ground | each picture or canvas in view has both ink and ground pixels, in both modes and both motion settings. A blank canvas passes a geometry check, so check the pixels |
| Fonts and hosts | all licensed, 0 foreign | every loaded face (`document.fonts`) has a license file beside it. 0 requests to another host |
| Body contrast in dark | 4.5:1, 3:1 large | measured by L5 in both schemes with `--scheme both`, the default. F23 asks for both modes. Look by hand only at the text L5 skipped |
| Picture is real | 1 | the picture L6 found is the product or the subject (F3), not a decorative shape |
| Contrast over pictures | 4.5:1, 3:1 large | for the text L5 skipped: sample the ink against the pixels around it at the worst moment, in motion if it moves |
| Clean load | 0 | console errors and failed requests |
| Tap and keys | every hover | every hover target answers to tap and to focus. Tab visits each. Enter and Space work on switches |

## Read the numbers

- Use the right contrast bar: text of 24 px or more passes at 3:1.
- A trade-off the owner chose (a library loop kept on purpose, a decorative timing) is a note with its number, not a failure.
- A word counter that disagrees with the eye is the counter's problem until shown otherwise: look at the screenshot before you fail it.

## The report

For every claim give the number, the width or profile, the run count and the method. Failures first, worst first. Then passes, then notes, then what was not checked. Paste the checker command and its last line.
