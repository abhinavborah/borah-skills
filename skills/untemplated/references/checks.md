# Checks

Measure from outside the page: a headless Chrome driven by playwright-core. The page under check is never changed.

## Setup

- **playwright-core.** Find an existing install (`npm ls -g playwright-core`, a project `node_modules`, or a `PW_DIR` the user names) or install it into a scratch folder (`npm i playwright-core`). Load it with `createRequire(PW_DIR + '/')`. Launch with `channel: 'chrome'` (installed Chrome; no browser download). Chrome only.
- **Classic scrollbar, forced to 15 px.** Many people browse with always-on scrollbars, and they change the layout width. Launch with `ignoreDefaultArgs: ['--hide-scrollbars']` and inject `html::-webkit-scrollbar{width:15px}` before the page's own code (an init script that waits for `<html>`). On macOS set to "Automatic", Chrome can switch to overlay bars mid-session; if the guard fails, start Chrome yourself with the per-process setting `-AppleShowScrollBars Always` and connect over CDP.
- **Guard.** Before every measurement, assert `document.documentElement.clientWidth == innerWidth - 15` on desktop. Discard any run where it fails. The phone profile (touch emulation) has overlay bars: there the guard is `clientWidth == innerWidth`.
- **Profiles, in this order.** Reduced motion first (`reducedMotion: 'reduce'`), then motion on. Desktop 1440 x 900, then phone 390 x 844 with `hasTouch`, `isMobile`, device scale 2. Dark, then light (`colorScheme`).

## The checks

| Check | Limit | How |
|---|---|---|
| Sideways scroll | none | phone: after `scrollTo(200, 0)`, `scrollX` is 0 and `scrollWidth <= clientWidth`; at the top and the end of the page |
| Smallest text | 11 px | smallest computed font size of visible text on the phone |
| First-screen words | 25 | walk visible text nodes inside the first viewport, join split-letter spans, count words with a letter or digit, navigation included. Exclude text that is not painted (opacity 0, hidden, or fully under an opaque plate); canvas text needs an eye |
| Idle frames | 0 in 2 s | init script wraps `requestAnimationFrame`; count **frames**, not callbacks (one frame can run several callbacks): count distinct frame timestamps. Pointer outside the window, 2 s after load. Both motion settings. Also list `document.getAnimations()` still running: a CSS loop is motion at rest too |
| Changed share | 5 percent | screenshot at rest, then during the effect; a pixel counts when its grey differs by more than 24 of 255 (a stricter variant: any channel over 8); cut the scrollbar strip out first |
| Time to rest | 2 s | from pointer leave (or the end of a tap stay) to the last changed frame |
| Boxed at rest | 0 | computed style of links, buttons, pictures, items: no border on 3 or more sides, no outline, no box shadow; the tracker has opacity 0 and zero size |
| Modes | right first frame | init script samples the ground on the first frame for system dark and light, with and without a stored choice; toggle, reload, the stored choice wins; a later system change does not override it |
| Reduced motion | no travel | no transform changes on scroll or hover; no animation or transition over 300 ms |
| Painted | ink and ground | each picture or canvas in view has both ink and ground pixels (a blank canvas passes a geometry check; check the pixels), both modes, both motion settings |
| Fonts and hosts | all licensed, 0 foreign | every loaded face (`document.fonts`) has a license file beside it; 0 requests to another host |
| Contrast | 4.5:1 below 24 px (18.66 px bold), 3:1 for larger | text on solid ground from computed colours; text over a picture or a moving element from pixels: sample the ink against the pixels around it at the worst moment, in motion if it moves |
| Clean load | 0 | console errors and failed requests |
| Tap and keys | every hover | every hover target answers to tap and to focus; Tab order visits each; Enter and Space work on switches |

## Reading the numbers

- Use the right contrast bar: text of 24 px or more passes at 3:1; failing it against 4.5:1 is a wrong call.
- A known trade-off the owner chose (a library loop kept on purpose, a decorative timing) is a note with its number, not a failure.
- A word counter that disagrees with the eye is the counter's problem until shown otherwise: look at the screenshot before failing.

## The report

For every claim: the number, the profile, the run count, the method. Failures first, worst first. Then passes, then notes, then what was not checked. State that the 15 px guard held, and how many runs it discarded.
