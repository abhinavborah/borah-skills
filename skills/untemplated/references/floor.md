# The taste floor

Every page, preset and new direction must pass these rules. It applies to apps, landing pages, portfolios, READMEs, decks, PDFs and videos. A preset may make a limit stricter, for example a first screen of 25 words on a portfolio. A preset never makes a limit looser. A page that fails one rule is not done.

Each rule is one line, then its check:

- `Check: measured (Ln)`: the layout script `scripts/check_layout.mjs` reports a failure under that id.
- `Check: review`: a person or a review agent judges it. Where checks.md gives a method (changed share, idle frames, modes), use it.

The layout ids: L1 a section narrower than the content width, L2 columns in one row that end apart, L3 horizontal overflow, L4 an empty band at a side at 1440 px, L5 body text contrast, L6 the first screen word count or no picture. checks.md holds their exact limits.

The floor has 39 rules on purpose: an agent can hold about that many one-line rules in mind. The detail behind them lives in grammar.md, checks.md and the preset files.

## Content

F1. Every sentence, number, label, quote and logo traces to the owner's content or a recorded source: no invented testimonials, customer logos, user counts or time-saved numbers, and a missing line is a visible `TODO(owner): ...`.
Check: review

F2. No filler marks: numbered eyebrows (`01 /`), `1 / 4` counters, scroll cues, corner numbers, decorative barcodes, fake status lines, micro-type as texture, a four-point sparkle star, a letter in a coloured square as a logo, or vector marks that look generated.
Check: review

F3. The first screen holds at most 60 words, navigation included, and a real picture of the product or subject.
Check: measured (L6)

F4. The headline says what the product does or what the page is, in plain words a visitor understands in 5 seconds.
Check: review

F5. A product picture is a real screenshot or live component of the product as it is now, and every date, version and number on the page is current.
Check: review

F6. Each view has one key number or fact, set large where the eye lands first, never buried in a sentence.
Check: review

F7. Less to read: short blocks, no wall of text, and no screen or scroll section that does not earn its place.
Check: review

F8. A qualifier such as "synthetic", "beta" or "sample" is said once where it matters, not on every screen until it reads as an apology.
Check: review

F9. A chart shows its claim honestly: paired results as pairs, near-equal values never as two bars that look the same, and no animated or rolling score.
Check: review

F10. Every source in a page or document is a real, underlined link to the page it cites.
Check: review

F11. Not-found and error pages use the project's design and give a way back. A default framework page is a fail.
Check: review

## Layout

F12. Every top-level section and its main child span the full content width. Set a readable measure through the content width or the type size, never by narrowing one paragraph under a heading.
Check: measured (L1)

F13. Columns and cards in one row end at the same line at the bottom.
Check: measured (L2)

F14. No horizontal overflow at any width or in any state.
Check: measured (L3)

F15. A page uses the width of a wide screen: no uneven empty band at a side of the viewport at 1440 px. A column pinned to one side fails, a centred reading column passes.
Check: measured (L4)

F16. One item leads each view and takes the space: an empty half of a screen is unfinished, and a grid of equal rounded cards with shadows is the template look.
Check: review

F17. Nothing is boxed for decoration at rest: no shadow on every item, no rings or tracking boxes at rest. A border is fine where it frames real content such as a product picture, a table or a form.
Check: review

F18. One idea carries the page, chosen for its subject. The page must not read as a template, a generic enterprise page or a costume (an old book, a film strip, a retro terminal, a sci-fi HUD).
Check: review

F19. The phone layout at 390 px is its own design: every hover has a tap and a keyboard path, and no text is under 11 px.
Check: review

## Type and colour

F20. Use at most two text faces that differ at a glance, such as a serif and a grotesk. A mono for labels or data may be a third face, and one more only for a script the others do not cover.
Check: review

F21. A name or title is set in one family. Contrast inside it comes only from size, weight or width.
Check: review

F22. Large type over a picture has no stroke, outline, halo or glow. Use placement, a heavy weight, a clearing mask or a plate instead.
Check: review

F23. Body text has a contrast of at least 4.5:1 against its ground, in both modes.
Check: measured (L5)

F24. One strong colour, chosen for the subject, carries the identity. It can be an accent or the subject's own pictures (a painting, a photo). Plain neutral ink with neither is bland, and a second loud colour or a colour on every icon is noise.
Check: review

F25. Soft gradients and fine grain are fine when they serve the ground. Stock looks are out: a purple-to-blue blob, glass on every surface, a centred headline over a dark mesh, Inter on slate.
Check: review

F26. Light and dark are two designed modes: follow the system setting on first load, let a stored choice win, never flash the wrong mode, and pass every rule in both.
Check: review

## Motion

F27. At rest the page is still: zero animation frames after load, and no marquee, breathing glow, play head or rolling counter.
Check: review

F28. A pointer effect stays inside one component, changes at most 5 percent of the viewport and is back at rest within 2 s. No page-wide field and no busy cursor.
Check: review

F29. Motion is small and has a purpose: answers take under 300 ms, frequent actions get none, an entry animation never replays after a sort, filter or page change, and a spring may overshoot about 10 percent on the way out but never on the way back.
Check: review

F30. Reduced motion removes travel, not content: every change becomes a short crossfade or an instant swap.
Check: review

F31. Content shows on the first paint: no entry gate and no long loader.
Check: review

## Assets and licenses

F32. Pictures are real: the product's own screens, the subject's own work, or public domain or CC0 images with source URL and license recorded. An item with no picture gets a text row, never a stand-in. No picture shows a real person's face or name without consent.
Check: review

F33. Every font has a license that allows the actual use (self-hosting, subsetting, a public repository, embedding in a PDF). Record each face with its license and file, and keep demo and personal-use files out of the page and the repo.
Check: review

F34. Icons come from one licensed set, appear only where they help a reader find something, and carry the credit their license asks for.
Check: review

F35. Take ideas from galleries, templates and other sites, never their code, text or pictures, unless the license allows the reuse.
Check: review

## Documents and video

F36. Every document (README, deck, proposal, architecture note, PDF) follows the project design file: its tokens, faces, one strong colour and image style.
Check: review

F37. In a PDF, page numbers and footers sit at the same position on every page and never overlap content.
Check: review

F38. A video opens on a designed frame, never a blank one, keeps the camera steady with no constant zoom in and out, and never flashes (at most 3 flashes in any second).
Check: review

F39. Video captions ship as a separate track (WebVTT or SRT) that the player centres, not burned into the picture.
Check: review
