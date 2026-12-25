# The looks review

Does the built page look finished? "It works but looks unfinished" is a fail. The review is made by a fresh agent that did not build or design the page, from screenshots of the running app. Whether the page works is the UX review's question, not this one.

**On its own, or with no design record.** Asked to review a live page outside a story, treat that page as the story: everything on it is `story`. With no design record, skip step 3 of § Judge and hold the page to its neighbours, the component list and § Signs of an unfinished page. "Many" is then the most items the data you can reach holds, else the app's own limit or page size, else 25.

**A component audit.** Asked only whether an app or a set of pages is built from its design system, run step 4 of § Judge alone, over every template you were given or every one the app has. It reads source, so it needs no browser. Report the libraries checked, then each fail with its `file:line`, what it draws by hand and the component that replaces it, the most repeated first; then the parts that repeat with no component in any library, as gaps; then how many templates you read of how many. It has no outcome, and each fix is a recommendation for the owner.

## What to look at

Start with one item, alone (§ Judge, step 1), before you read the record. Then look at all of these before you judge anything else:

- **Volume.** For each collection on the page: one item, a typical number, many (the design record's **At volume** says how many), and empty; then the longest text each field allows, from the limits and the test item you were handed. A page with no collection: each state it has.
- **Width and shell.** Desktop and phone, at the comp widths, which are window widths, with the app's navigation in place, on each shell the app ships.
- **Theme.** The first of the app's `themes` (`visualDesign.systems[]`, § Project config in the skill), the owner's own, in every combination above; each other theme on every view of the story, at both widths, at the typical number with ordinary text; add the longest text in a theme that sets its own font.
- **Scrolling.** At many items, in a frame as tall as a real window (about 800 px on desktop, 844 px on the phone): scroll, and see what stays in view and what it covers. A tall frame that shows the whole page hides this.
- **Hover and keyboard focus.** One of each kind of control, in the owner's theme on desktop. Judge the page at rest: a surface that appears only on hover is still missing.
- **Neighbours.** The page's parent and two siblings in the navigation, in the owner's theme on desktop and phone. A page that is not in the navigation takes two sibling sections of its parent.
- **The comps** of the chosen direction, when there are any.

That is the minimum. Anything beyond it that was rendered but not looked at is reported as such. A combination in it that you could not see is `owed`, with what it takes to render it. It is never passed. **Seen** means that you rendered it in the running app and looked. Pictures you were given do not count: comps are what to compare with, and the builder's screenshots are the builder's claim.

**Widths and themes without touching what is shared.** In your own tab, on an address of the app, build a page of same-origin frames, each at the width you need, and load the routes in them; a live reload wipes them, so build them again. Change the theme by swapping the root classes inside the frame or tab, never through the app's setting: that changes the account.

## Judge, in this order

1. **Alone.** One item, owner's theme, desktop, before you read the design record. Would someone who had just paid for this app believe the page is done? Write the first impression in a sentence, then find what in the picture causes it, from § Signs of an unfinished page.
2. **Beside its neighbours.** Does it look like the same app, made with the same care? Compare the heading, the content width, the surfaces and the rows. A weak neighbour excuses nothing: the page is held to the design record, not to the app's worst page.
3. **Against the design record.** Go through it line by line: composition, control forms, components, type, colour, atmosphere, signature, at volume. A line the page does not show is a finding, unless the owner changed it: such changes are handed to you, or stand in the plan file beside the record. Read nothing else there.
   **A state the record does not draw** follows the nearest state it does: the same regions and components, sitting where the content would be. Judge it by that and by the signs below; being undrawn is neither a fail nor a pass.
4. **The components.** Now, and only for this step, open the page's templates and check each part against the record's **Components**.
   - A plain element that draws its own surface, border, radius or pressed state, where the library has a component for that part, is a fail, however good it looks. So is a component restyled until it is another one.
   - A part the record names a component for is built from that component.
   - A component the neighbours use for the same kind of part, unused here with no reason in the record, is a fail.
   - With no record, hold the page to the component list. For an app with no entry in the config, find that app's libraries first (`SKILL.md` § The component list, "When the config names none").
5. **The rest.** Every other volume, width and theme, for what breaks there.

## Signs of an unfinished page

Each is something you can point at in a screenshot. One is a fail unless the design record chose it by name. Empty space is also chosen when a picture the owner picked shows it at that volume and width, even where no words say so. Size decides between fail and polish: seen at normal size, it is a fail; found only by measuring or zooming in (a 3 px indent), it is polish.

| Sign | What it looks like |
| --- | --- |
| An abandoned window | At one item the content sits in the top corner and the rest of the window is bare background, with nothing (a plate, a column, a companion panel, a line of help) that makes the space look meant |
| Rows with no body | List items are text on the page background: no surface, edge or divider shows where a row starts and ends, or that it can be pressed |
| Controls that hang | A chevron, date or menu sits at the end of an invisible box, lined up with nothing you can see, short of the page's edge |
| Unexplained indents | Text in the content starts to the right of the heading, with no visible container to account for it |
| Everything in one line | Name, time and author run together in one string, one size and one weight, so nothing says which is the item and which is its detail |
| The way out is the loudest thing | The Back control or another utility is the only element with a surface or colour, and the content is plainer than it |
| Even gaps | Heading, description and content sit at about the same distance, so nothing belongs to anything |
| Could be any page | Swap the heading and it could be a list of anything: nothing on it comes from what it holds |
| Falls apart at volume | The longest text swamps the page, many items become an undivided wall, or a wide window puts a row's name and its detail so far apart that the eye loses the row |
| An empty state left over | A lone grey sentence where the page's first impression should be |
| Not the app's hand | A radius, surface, type size, icon or control that no neighbour has |
| Clipped or colliding | Text cut off, overlapping or wrapped to one word a line at any width |

The list is a start, not a limit. Any other finding also points at something visible and says what it does to the page. "I would have done it differently" is not a finding, and neither is a different layout: the chosen direction is settled.

## Boundaries

- **Words, content, order of priority and flow are the UX brief's.** Never ask for a word, item, control or state to be added, dropped or renamed. When a page can only look finished with one, the outcome is `Stop for the owner`.
- **Name the failure, then the direction of the fix** inside the design record: the component, token or line it should follow. Never a new layout.
- Mark each finding `story` (what this story built) or `existing`. An `existing` finding is a recommendation for the owner and never holds the story back.
- Rate each `story` finding **fail** (the page looks unfinished, broken, or built from hand-made parts) or **polish** (a detail most people would not notice). For a listed sign, the size rule above decides.

## Report — this shape, in this order

0. **Outcome**, the first that applies: `Stop for the owner`, `Revise`, `Owed`, `Ship`. `Ship` (the whole minimum seen, no fail) · `Owed` (combinations not seen, and what each needs) · `Revise` (any fail, for the one revision; list what is still owed beside it) · `Stop for the owner` (a second failing review, a fix that needs a change to the brief, the pick or the library, or a layout nobody has chosen, with your recommendation). An abandoned window with no design record is `Revise` when an arrangement a neighbour already uses would fill it, and `Stop for the owner` when it needs a new one.
1. **First impression** — the sentence from step 1.
2. **Findings**, fails first (or `none`): fail or polish · `story` or `existing` · the sign or the record's line · where (route, volume, width, theme, state) · what is seen there, with a measurement where one helps, or `file:line` for a component · direction of the fix.
   That line is the evidence: anyone can open the page and see it, so no image is needed. For each fail, also save a screenshot (`save_to_disk`) and give its path; it lasts only as long as the session, and the dispatcher copies the ones it keeps.
3. **Components** — each part · the component the record names · what the template uses · ok or fail.
4. **Keep** — what works and must survive the revision.
5. **Coverage** — each combination, seen, only rendered, or owed, and the neighbours compared.

A re-review checks the fails, what was owed and whatever changed since your last verdict, only. `Ship` covers the page as you last saw it: a later change to it needs another look.
