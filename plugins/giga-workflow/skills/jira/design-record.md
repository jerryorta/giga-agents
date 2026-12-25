# Phase 2.9: Visual Design — detail

## Size it

Answer from the ticket, the UX brief, the routing files and the live view's template. **Any yes makes it a page:**

1. **New view.** Does the story add a route that renders a view the app does not have, or a new tab, step or full-screen dialog that fills the content area?
2. **New composition.** List the live view's top-level regions (heading, toolbar, each section, the main collection) and mark each one the story adds, removes, moves, or gives another form (a list becomes a table or cards). Is it half of them or more?
3. **Asked for.** Does the ticket, or the owner, call it a redesign, a rebuild or a new layout of a page?

A redirect, a guard, or a second route to an existing view is not a new view. When 1 or 2 is a close call, it is a page.

**Who chooses a page's layout:** the owner, when the `visualDesign.systems[]` entry that covers the page's app has `ownerPicksLayout: true`; the design step, in every other case (no flag, or no entry). A story with pages in several apps waits when any of them has the flag.

| Size | Run | Owner, where the flag is set |
| --- | --- | --- |
| **page** | the full method, two or three directions | **picks before anything is planned** |
| **page**, two or more linked views in this story (a list and its detail page) | one run for them together | **one pick for all of them** |
| **change**: anything else that changes how something looks | one direction, no comps | not asked; Phase 6.6 judges the result |

Say the size and the answer that decided it, in one line.

**A record is complete** when it has every line of the format, **At volume** and **States** included. One that came with the ticket or was made elsewhere is completed before the plan, without changing the layout.

**Already chosen.** When the plan file's front matter has `designPick:`, the owner has chosen. Take `## Design record` and go to Phase 3. Only the owner's own answer ever sets `designPick:`; a comp linked in the ticket (Phase 2.5) is input to the directions, not a pick. Where the flag is not set, a `## Design record` for the page is settled the same way without `designPick:`. With `## Design options` and neither, the options are drawn and waiting: go to § A page, step 3 (step 4 when you were given the owner's answer).

Either way other stories may have shipped since. Before planning, check with `git log` whether the view's files or its routes changed after the brief was saved, and bring the brief and the record up to date with what they hold now. A change that makes the layout impossible goes back to whoever chose it.

## A change

In your own context, load `giga-ux:visual-design` and take one direction to its design record. Write it to the plan file under `## Design record`. A part no library component can draw is a decision for the owner: ask, or return `NEEDS_HUMAN` in an autonomous run.

## A page

1. **Spawn one `general-purpose` agent at `model: opus`.** Tell it to load `giga-ux:visual-design` and run steps 1 to 5 at full size, stopping before the choice. Give it the UX brief, the Phase 2.5 comp summary, the routes, the app and its port, and the folder for its files: `<plans.repo>/<board>/assets/<KEY>/design/`. It returns the design records, the path of the pick sheet (`pick.html`), its recommendation, the gaps, Identity bends and questions for the owner, which frames it looked at and which it only rendered, and any Creative room draft, and stops any server it started. It edits no file of this repo.
2. **Save the state** in the story's plan file: the UX brief under `## UX brief`, the design records under `## Design options`, with the pick sheet's path and the recommendation. Commit the plans repo, by its push rule (`plans.autoPush`).
3. **Choose.** Where the flag is not set, take the direction by `giga-ux:visual-design` step 6 and go to step 4 without stopping. Where it is set, get the owner's pick:
   - **Interactive:** open the pick sheet for the user (`open` on macOS, `xdg-open` on Linux) and print its path, each direction in one line, your recommendation, and what each needs decided (gaps, bends, questions), in plain words. Then stop and wait. Do not enter plan mode first.
   - **Autonomous:** stop here, by `${CLAUDE_SKILL_DIR}/../epic-loop/autonomy-contract.md` §7.6. The recommended direction is not a default you may take.
4. **Record it.** *Chosen by the design step:* write the direction under `## Design record`, with its first line saying that the design step chose it and why, and the bends, gaps and questions it did not take; cut `## Design options` to one line per direction, keep the pick sheet's path, and never set `designPick:`. *Picked by the owner:* an answer that turns every direction down is not a pick: go back to step 1 with the owner's reasons, once per answer. Otherwise set `designPick: "<the answer in the owner's words> (<date>)"` in the front matter. Write the picked direction, revised to the answer and to each question answered, under `## Design record`, and cut `## Design options` to one line per direction. A mix gets its comps drawn again for the looks review, without a second pick.

A direction the owner picked that needs a component the library lacks adds that component to the library in this story, as a slice of its own. The pick is the owner's yes to it. A question left open is not a yes: build the layout as its record says for a no.
