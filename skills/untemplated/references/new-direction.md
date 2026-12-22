# New direction

Use this mode when no preset fits and the user asks for something new. Agents research real references, propose 2 or 3 directions, and deliver one moodboard PDF. The user reviews the PDF before anything is built.

The output is fixed:

- one PDF, A4 landscape, built by `scripts/moodboard_pdf.mjs <data.json> <out.pdf>` from `assets/moodboard/moodboard.html`;
- 6 to 8 references that the agent opened, each with its link and the date it was opened (8 is the most that fits one page at a readable size; if you opened more, keep the best 8);
- 2 or 3 directions; each has a preset file in the preset schema, palette swatches with hex values, a type specimen and one sample screen as an image;
- screenshots of other sites stay on the user's machine. They never go into a repo, a commit or a publish.

## 0. Set up a private work folder

Make one folder in the user's project that git ignores, for example `.design-research/<YYYY-MM-DD>/`. Add it to `.gitignore` first, then put everything in it: `data.json`, `refs/` (screenshots), `screens/` (sample screens), `presets/` (draft preset files) and the PDF. The script stops with exit 1, before it writes the PDF, when a reference screenshot (any ref without `placeholder: true`) or the PDF that holds it sits in a git work tree and is not ignored. Fix the folder; do not reach for `--allow-tracked`. That flag is only for a folder the user has confirmed is never committed.

## 1. Read the brief

Read the brief, then the project's `DESIGN.md` if there is one (template: `references/design-file.md`). Write down:

- the subject, the audience and the one job of the page;
- the real content you have: copy, data, pictures, a product screen;
- what the user has already rejected, word for word if they wrote it down;
- the surfaces the direction must serve (app, README, deck, PDF, video).

Write the brief in one line of at most 160 characters. It goes on the cover.

## 2. Research

Open every reference you cite. A search result, a snippet or a summary from memory is not a reference.

### Where to look

| Kind | Examples | Use it for |
|---|---|---|
| Real product sites | the user's competitors and neighbours; studios that made sites in the same field | what this audience already reads, and what to avoid |
| Curated galleries | Siteinspire, Fonts In Use | finding studios and real sites; then open the site itself |
| Type foundries | libre foundries such as Velvetyne; Google Fonts for OFL faces | faces with character that can be self-hosted, and their license |
| Museum open access | The Met, Art Institute of Chicago, Smithsonian Open Access | real pictures with a clear license, to print or to study |
| Print and archive | type specimens, posters, manuals in public archives | layout and type ideas that are not from the web |

Facts checked on 2026-12-22, from the pages opened that day:

- The Met puts images of public-domain works under CC0 since 2017-02-07 (`metmuseum.org/policies/image-resources`).
- The Art Institute of Chicago puts public-domain images under CC0 and asks for an "artist, title, date" caption (`artic.edu/open-access/open-access-images`).
- Smithsonian Open Access offers over 5.2 million 2D and 3D items to reuse without asking (`si.edu/openaccess`).
- Velvetyne's home page did not state a license. Read the license file of each family before you use it.

A gallery is an index, not a reference. Follow it to the real site and cite that. Take at most 2 references from one gallery and at least 3 kinds from the table above.

### What to record for each reference

Record these in `data.json` as you go, not at the end:

- `title`: the page or the site name;
- `url`: the link you opened (http or https);
- `date`: the date you opened it, `YYYY-MM-DD`;
- `kind`: one of the kinds above, in a few words;
- `seen`: what you saw on the page, in one line. Describe the page, not its reputation;
- `why`: why it matters for this brief, in one line;
- `image`: a local screenshot path, in the private folder. If the page did not load in a browser, you have no screenshot and no reference.

Set `placeholder: true` only for an image you drew yourself as a stand-in, as the sample does. The PDF then labels it.

### Reject a source when

- you could not open it (login, paywall, error page, region block);
- you only saw it in a search snippet, an AI summary or a list post;
- it is a template, a theme or a UI kit for sale, or a clone of one;
- it is the same studio or the same site as a reference you already have;
- you would reuse something from it (a font, a picture, code) and its license is unclear;
- it shows a look the user already rejected, unless you cite it as "what to avoid".

Write rejected sources in your notes with the reason. Do not put them in the PDF.

## 3. Form the directions

Form 2 or 3 directions. Each is a full preset: it fills the preset schema in `references/presets/` (frontmatter `id`, `name`, `modes`, `fits`, `does_not_fit`, `origin`; sections Look in one line, Tokens, Type, Layout, Motion, Signature move, Bans, Checks). Write each draft to `presets/<id>.md` in the private folder.

Directions must differ on more than colour. Each pair must differ on at least two of: type (families or roles), layout (the unit of the page and where the picture sits), the picture treatment, and the one answer to interaction. The script catches only the plain case: two directions with the same face names and the same `layout` line (it ignores case and outer spaces). A reworded layout line passes the script, so you still review each pair by eye against this rule.

Tie each direction to the brief and to at least two references. Say which in the preset's `origin` line, without private names.

### Anti-sloppy rules

- No direction is a recolour of another.
- No stock gradient blob, glass card, glow or purple default, unless the brief gives a reason. Write the reason in the preset.
- No Inter on slate, no hero with three equal cards, no centred headline over a dark mesh.
- Every claim of what a reference shows comes from opening it. If you did not see it, do not write it.
- Every number on a sample screen is real or marked `TODO(owner)`.
- At most two text faces per direction that differ at a glance, plus a mono for labels or data (F20 in `references/floor.md`); one accent per mode.
- The floor in `references/floor.md` applies to every direction, as to every preset.

## 4. Build one sample screen per direction

1. Build the first screen as HTML from the project's real content: its real words, its real product screen or picture. Use the direction's tokens and faces. A missing line is a visible `TODO(owner): ...`.
2. Run the layout checks at both widths and fix every finding: `node scripts/check_layout.mjs screens/<id>.html --widths 1440,390`. Exit 0 is a pass. The ids are in `references/checks.md`.
3. Review the floor rules marked `Check: review` by eye, against the screen at both widths.
4. Render the PNG at 1440 x 900: `node scripts/moodboard_pdf.mjs --shot screens/<id>.html screens/<id>.png`.
5. Write the result in the direction's `checks` line, for example "L1 to L6 pass at 1440 and 390; floor review done".

The sample screen is your own work, built from the project's content, so it may later go into the project. The reference screenshots may not.

## 5. Build the PDF

Fill `data.json` in the shape of `assets/moodboard/sample.json`:

- `title`, `brief` (one line), `date`, `by`;
- `refs`: 6 to 8 entries as in step 2; `seen` and `why` at most 120 characters each;
- `directions`: 2 or 3 entries with `id`, `name`, `look`, `layout`, `swatches` (3 to 6, `#RRGGBB`), `type` (1 to 3 roles with `name`, `family` as a CSS stack, `license`, `sample`), `screen`, `preset`, `fits`, `does_not_fit`, `checks`;
- `compare`: at least 3 rows, each a `label` and one value per direction;
- `fonts` (optional): `family` and a local `file` for faces that are not on the system.

Name the face you propose in `name` and its real license in `license`, for example `OFL-1.1`. Prefer faces that can be self-hosted. `family` may end in system faces, but only as a fallback for rendering. When the named face is neither installed nor in `fonts`, the PDF draws the fallback and its type row says so. The sample does this: it names OFL faces that are not in the repo.

Then run:

```sh
node scripts/moodboard_pdf.mjs .design-research/<date>/data.json .design-research/<date>/moodboard.pdf
```

The script needs playwright or playwright-core from the environment: set `NODE_PATH`, or `PW_DIR` to a `node_modules` folder. It uses playwright's chromium, then an installed Chrome. Exit 1 means invalid data (each problem on its own line) or screenshots in a folder git can commit (step 0); exit 2 means no playwright or no browser. It blocks every request that is not a local file, so fonts must be system faces or local files.

The PDF has 5 or 6 pages: a cover with the brief in one line, one page of references, one page per direction, and a page that compares them. Before you send it, render each page (`pdftoppm -r 60 -png moodboard.pdf p`) and look at each one. Check that no text is cut off, every image loaded, and the file is under 3 MB.

## 6. Ask the user

Give the user the PDF path and ask one question: pick one direction, combine two (say what to keep from each), or reject them all and say what is missing. Build nothing before the answer.

- **Pick.** The chosen draft becomes the project's preset: copy it next to the project's `DESIGN.md` and name it there. It goes into the skill's `references/presets/` only when the user asks, with an `origin` line free of private names.
- **Combine.** Follow `references/combining.md`, then write the result as one preset file.
- **Reject.** Record the reason in `DESIGN.md`, add it to the bans, and start again from step 2 with the reason as a filter.

Keep the private folder until the project ships. Delete it when the user says so.
