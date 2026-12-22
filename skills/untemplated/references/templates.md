# Templates: post, list, about

A template is one design that every entry is built from. Design it from the hardest real entry first (the longest title, the widest table, the tallest picture), then check the normal one. Values marked "guess" are common reading defaults, not measured in the source pages.

## Every template

- One template file with named slots; list every slot and what fills it. Every page is built from it, by hand or by a small build script with self-checks (no unfilled slot).
- The core grammar holds: still at rest, nothing boxed, one accent, two modes, a phone design, reduced motion, real content only.
- One `h1`, no skipped heading level.

## Post

- **Measure.** Body text 45 to 90 characters per line at 1440 (guess: aim near 66). Body at least 16 px on desktop and phone (guess); line height about 1.5.
- **Wide content stays inside.** Code blocks and tables scroll inside their own box (`overflow-x: auto`, focusable with `tabindex="0"` and a label), never the page. Long links break: `overflow-wrap: anywhere` on the text column.
- **Long title.** Wraps; no ellipsis hides words; size steps down for long titles rather than overflowing.
- **Pictures.** Fit the column; a tall picture is capped below the viewport height (`max-height: 85vh`, guess) and keeps its ratio. Printed by default, true on request; a figure a reader must study (a chart, a spectrogram) may stay true.
- **Footnotes.** Each mark links to its note and each note links back, by mouse and keyboard.
- **Previous and next** follow the post list order. An entry with no body links to a `TODO(owner)` page or is skipped, never invented.
- **Meta.** Date and tags from the entry only. No reading time or view count unless the content has it.
- **Stress set.** Build one entry with the hardest real cases the content can have: a title of 25 words or more, an unbroken link or path, a code line of 150 characters or more, a wide table, a tall or very wide picture, nested lists, many notes, a long word in a heading, an empty optional slot. Check it at 390 and 1440 with no sideways scroll.

## List (posts, projects)

- Rows, not cards: date, title, one fact read from the entry. Nothing boxed at rest.
- The one tracking box answers on a row, with a readout read from the entry (kind, date, word count, link target).
- A row with a real picture may print it small and reveal it on interaction; a row with none stays a text row, never a stand-in.
- The first screen of a list still obeys the word budget if it is the home page; a dedicated list page may hold more, but no counters, no `1 / 4`, no tags cloud.

## About

- The fewest words that are true. Missing text is a visible `TODO(owner): ...`.
- One picture at most, printed, true on request; never a photo of people who have not agreed to be shown.
- Links as words, not an icon row. No skills bars, no percentages, no logo wall.
