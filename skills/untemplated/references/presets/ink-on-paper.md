---
id: ink-on-paper
name: Ink on paper
modes: [operate, read, persuade]
fits: A working tool and its documents (app screens, a landing page, a PDF proposal and deck) that must read as one serious, warm paper system with real numbers and real sources.
does_not_fit: A playful consumer brand, a page that needs a saturated brand colour, a portfolio led by one picture, or a project with no public-domain paintings to stand in for photography.
origin: The Lacuna app, its landing page and its PDF pack, December 2026.
---

# Ink on paper

## Look in one line

Near-black ink on white and warm paper, a serif for titles and quoted words, a clear sans for the interface, one brick colour that means "missing", and public-domain paintings as the only strong colour.

## Tokens

Light is the base. Dark is "a room lit by a candle": umber paper, parchment ink, the brick kept warm. Every text colour is at least 4.5:1 on background, card, muted and popover in both modes.

```css
:root {
  --ink: #17181c;            /* deepest ink: dark sections, headings in print */
  --background: #ffffff;
  --foreground: #1b1c20;
  --card: #ffffff;
  --popover: #ffffff;
  --primary: #202227;        /* primary button; fill below */
  --primary-foreground: #ffffff;
  --link: #2f4a6b;           /* every link and every source, underlined */
  --secondary: #f3f1ec;
  --muted: #faf9f6;
  --muted-foreground: #595a60;
  --accent: #f4f0e6;
  --border: #e8e6e1;
  --input: #d8d5ce;
  --ring: #6b7280;
  --destructive: #a3321f;
  --sand: #f3f1ec;           /* table heads, rule rows */
  --mint: #ebf0ea;           /* "code" chip, a decided or safe state */
  --mint-ink: #3a5943;
  --amber: #f8efea;          /* the brick: only a thing that is missing */
  --amber-ink: #8f3e29;
  --stamp: #c08b7a;          /* dashed gap outline */
  --highlight: #f3dccb;      /* quote mark drawn over source text */
  --selection: #eadfc6;
  --radius: 0.625rem;
  --fill-primary: linear-gradient(180deg, #383b43 0%, #1d1f24 100%);
  --shadow-control: inset 0 1px 0 rgb(255 255 255 / 0.18), 0 1px 2px rgb(23 24 28 / 0.28);
  --shadow-sheet: 0 1px 2px rgb(23 24 28 / 0.06), 0 8px 24px -12px rgb(23 24 28 / 0.18);
  --frame-ember: #f5dcc3;    /* soft gradient colours sampled from the hero painting */
  --frame-haze: #cfdadd;
  --frame-top: #f8f5ef;
  --frame-bottom: #ebe9e3;
  --paper-top: #fffefb;
  --paper-bottom: #faf6ee;
}
.dark {
  --ink: #0b0a08;
  --background: #171510;
  --foreground: #ece5d6;
  --card: #1f1c16;
  --popover: #23201a;
  --primary: #ece5d6;
  --primary-foreground: #1b1915;
  --link: #a9bfdb;
  --secondary: #2a2620;
  --muted: #1c1a15;
  --muted-foreground: #aaa293;
  --accent: #2c281f;
  --border: #36322a;
  --input: #4a453b;
  --ring: #a8a193;
  --destructive: #ec8a72;
  --sand: #262219;
  --mint: #1d2820;
  --mint-ink: #9fc6a8;
  --amber: #35211a;
  --amber-ink: #ee9f84;
  --stamp: #b5806e;
  --highlight: #5a3526;
  --selection: #4d3b26;
  --fill-primary: linear-gradient(180deg, #f4eee2 0%, #dcd4c3 100%);
  --shadow-control: inset 0 1px 0 rgb(255 255 255 / 0.35), 0 1px 2px rgb(0 0 0 / 0.5);
  --shadow-sheet: 0 1px 2px rgb(0 0 0 / 0.35), 0 8px 24px -12px rgb(0 0 0 / 0.6);
  --frame-ember: #3a2418;
  --frame-haze: #1c2527;
  --frame-top: #1a1813;
  --frame-bottom: #13120e;
  --paper-top: #2a261f;
  --paper-bottom: #24211a;
  color-scheme: dark;
}
.dark img { filter: brightness(0.82) saturate(0.92); } /* paintings do not glare */
```

Grain: one 220 px SVG tile, `feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2"`, blended `soft-light`, opacity 0.55 over paintings and dark sections. On dark paper, drop the grain and keep only the paper gradient.

Print pack: the light values only, `print-color-adjust: exact`, page ground `--muted` (`#faf9f6`).

Names that mean something else here: `--accent` is a pale surface (the shadcn meaning) and `--ink` is the dark-section ground. In DESIGN.md write `--ground` = `--background`, `--ink` = `--foreground`, `--dim` = `--muted-foreground`, `--accent` = `--amber-ink` (the one strong colour, the brick), `--line` = `--border`.

Modes: the `.dark` class above must meet F26. Follow the system setting on first load, give one switch, let a stored choice win, and set the class from a script in the head before first paint, so the wrong mode never flashes.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Newsreader, weight 500, roman and italic | page titles, section titles, the one key number, words quoted from a source document | landing h1 44 px, 60 px from md, 72 px from xl, line height 1.05, -0.02em; section h2 36 to 60 px; key number 60 to 72 px; status title 36 to 48 px | SIL OFL 1.1 |
| Instrument Sans, 400 to 700 | interface, body, buttons, tables, labels | body 16 to 20 px, line height 1.6 (relaxed); labels 14 px; small caps label 14 px, tracking 0.14em, upper case | SIL OFL 1.1 |

The two faces must be told apart at a glance: serif for what a document says, sans for what the tool says. Headings h1 to h3 take -0.018em tracking. Use tabular numbers for every count, date and money value.

| Surface | Body | Titles | Key number |
|---|---|---|---|
| Proposal, A4 | 9.4pt/1.5 sans; lead 11.5pt | h1 35pt/1.06, h2 19pt/1.18, serif 500 | stat 26pt serif |
| Deck, 1280 x 720 | 21px/1.45 sans in muted ink, max 60ch | h1 64px/1.08, h2 48px/1.1, serif 500 | 200px serif in `--amber-ink`, line height 0.8 |

## Layout

- Landing: one content width for every section, `max-width: 64rem`, `70.4rem` from `90rem` wide. Backgrounds and paintings stay full width. Header, hero, statement, story, dark section and footer share the same left and right edges.
- Landing first view: the headline says what the tool does, one or two lines of subline, two actions, three real counts, then a live picture of the real product (the same data the app starts from) in a painting frame with radius 16 px and grain. Label synthetic data as synthetic.
- App pages (operate): no max-width cap; the work area fills the window. Painting banners on app pages stay short (about 144 px from md).
- Dark sections: `--ink` ground, white text, the painting on one side under a mask, the text column beside it.
- Cards and columns in one row share row tracks, so labels, dividers and bottoms line up.
- Proposal: A4 sheets, padding `13mm 16mm 8mm`, flex column, the footer pushed down with `margin-top: auto`, so every page's footer starts at the same height. Sources in a two-column list, each one an underlined link.
- Deck: slides 1280 x 720, padding `56px 80px 72px`; footer absolutely placed at `bottom: 24px`, height 18 px, so it never moves with content.
- Not-found and error pages use the app's own type: seal, small caps code, serif title with the brick word, two actions.

## Motion

Small and purposeful. Easing `cubic-bezier(0.16, 1, 0.3, 1)` unless stated.

| Name | What it does | Time |
|---|---|---|
| rise | content arrives: 8 px down only, opacity stays 1 | 420 ms, 40 ms stagger |
| pen | the brick underline draws once, like a reviewer's pen; the word shows without it | 700 ms, `cubic-bezier(0.65, 0, 0.35, 1)`, 500 ms delay |
| ink-in | a highlight fills behind quoted source text, an answer to a jump | 240 ms |
| land | a slip lands, an answer to an action | 280 ms |
| press | the seal is pressed, only after a new approval | 280 ms |
| gap-in | the dashed gap fills as it scrolls into view (scroll timeline; end state without support) | scroll-driven |
| buttons | press scale 0.98; arrow moves 4 px on hover | 200 ms ease-out |

This table meets the floor. Content shows on the first paint (F31): `rise` moves content but never starts it at opacity 0. Every answer (`ink-in`, `land`, `press`, buttons) takes under 300 ms (F29). The source app ran `rise` from opacity 0, `ink-in` at 700 ms, `land` at 520 ms and `press` at 360 ms; do not copy those values.

Reduced motion sets every animation and transition to 0.01 ms, and sets `animation: none` on `gap-in`, because the duration override does not stop a scroll timeline. No scroll-linked motion runs under reduced motion. No `rise` on table rows or other frequent views. Jumps to a quote are instant, never a smooth scroll through a long file. The source app also ran a 28 s endless drift on the hero painting; the floor (F27) forbids motion at rest, so leave it out.

## Signature move

The missing thing is drawn. One brick colour (`--amber-ink` on `--amber`) means only "this is missing". The key word in the headline is set in brick italic with a hand-drawn underline that draws once. In a sentence, the missing word is a dashed gap in `--stamp`. In the footer, the name runs the full width with the painting showing through the letters and one letter left as a dashed gap.

Paintings: public-domain works (Turner, ter Borch in the source) carry the only strong colour, behind the product picture and dark sections, with a soft gradient sampled from the painting and tasteful grain. Credit each painting with its source and license.

## Bans

- A hero with large empty space, or a first view where a visitor cannot tell what the tool does. Show a real picture of the product and a headline that names the job.
- A hero demo that does not match the real product. Build it from the same data and code the app uses.
- A paragraph under a heading narrower than the content below it. Every section spans the one content width.
- Side-by-side columns that end at different heights, or cards of unequal height in one row.
- A max-width cap on app pages that leaves blank space on the right of a wide screen.
- In a PDF: page numbers that overlap content, or footers that start at different heights on different pages.
- A wall of text, or a key number that is easy to miss. Make the one key number large, in the serif.
- A source that is not a real, underlined link.
- A document (proposal, deck, architecture) that does not use these tokens and faces.
- Plain neutral ink with no warmth, purple, envelope icons, or two faces that cannot be told apart.
- Long scrolling stories; three steps, not five.
- One qualifier word repeated on every screen until it reads as an apology.
- A not-found or error page in a default style.
- Icons or images used without the credit their license needs. Lucide icons are ISC: ship the notice.
- Customer logos, quotes or time-saved numbers with no source. An animated score or rolling counter.
- In a video: constant zoom, flashing images, captions burned in and left aligned, a blank white first frame.

## Checks

- Layout: `L1` (every section spans the content width), `L2` (columns end level), `L4` (no uneven empty band on app pages at 1440), `L6` (first screen shows the product and stays under 60 words), `L5` (body contrast in both modes), `L3` (no sideways scroll).
- Floor: `F3` to `F6` (first screen, headline, real product picture, one large key number), `F8` (qualifier said once), `F10` (sources are links), `F11` (designed not-found page), `F12`, `F13`, `F15` (width, level columns, no cap), `F17` (met with the two named shadows only: `--shadow-control` on buttons and inputs, `--shadow-sheet` on paper sheets; nothing else boxed at rest), `F20` (two faces that differ), `F24` and `F25` (one strong colour, soft gradients and grain), `F27` and `F29` (still at rest, small motion), `F32` and `F34` (paintings and icons credited), `F36` and `F37` (documents in this system, fixed PDF footers), `F38` and `F39` (video).
- Print: render each PDF page and confirm the footer starts at the same height on every page and no page number touches content.
