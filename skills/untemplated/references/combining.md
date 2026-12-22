# Combining directions

From one finished merge (Frames + Atlas: a contact-sheet first screen that becomes an anatomy plate on scroll), reviewed and passed on every hard rule. The method below is general; the example shows it once.

## Method

1. **Name what makes each direction work.** One line each: its idea and its signature move (`directions.md`). These are what survive.
2. **List every conflict.** Two directions almost always collide on:
   - the answer device (gate, lens, ring, loupe box): the page gets one tracker;
   - the text answer (subtitle, readout, tag): one place where words answer;
   - accents: at most one per mode;
   - display faces: one display face, one mono;
   - layout unit (sheet per screen, contact sheet, plate, object filling the sheet);
   - the order a visitor meets them.
3. **Resolve each conflict by keeping one, never by stacking both.** Fusing two devices into one hybrid (a box with a ring cut in it) still shows two answers at once: choose. What a dropped device did, the kept one must now do.
4. **Join them in time or space, not on top of each other.** Give each direction its own screen or its own region, and make one element carry the visitor from one to the other (in the example, the title travels from the first screen into the plate).
5. **Re-run the grammar on the result.** Merges break "still at rest" most often: libraries added for the join can keep idle loops. Load anything the join needs only when motion is on; reduced motion gets a still version of the join.
6. **Write the note.** What came from each, each conflict and its resolution, and what is left open for the owner.

## The example, as a pattern

| Conflict | Resolution |
|---|---|
| Two trackers (Frames gate, Atlas box) | Kept the gate. The Atlas box was not ported; the gate is the one tracker |
| Two text answers (Frames subtitle, Atlas readout) | Kept the subtitle as the only text answer |
| Two title faces | One family for the title on both screens |
| Two layouts | Screen one is the contact sheet, screen two is the plate; the title travels between them on scroll |
| Join motion | A scroll library and smooth scrolling load only with motion on; reduced motion and script off fetch no library, show the plate centred and leave the title on screen one |

What the merge kept from the second direction (Atlas): the plate print, the lens that follows the pointer, the leader line and dot, the map of words to parts, and its face for the link words.

## Checks specific to a merge

- One tracker, one text answer, one accent, one display face on the whole page.
- Two-direction pages run long: the first screen still holds at most 25 words.
- Measure idle frames with motion on separately; the join is where loops hide.
- Words that cross a picture or a moving title during the join: measure their lowest contrast in motion, against 3:1 for large text.
