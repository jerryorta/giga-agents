---
name: visual-design
description: Use when a page, view or component in an app that already has a design system needs its visual design, whether a new view after its UX frame, a redesign, or a refinement of a live view, and the result should be the best visual experience the system can give rather than its most generic arrangement. Decides theme use, style, appeal, layout and control form (a labelled or an icon button; a list, a table or cards), the library component behind each part, and where a design system's rules leave room for a creative solution. Not for a brand with no design system (frontend-design:frontend-design), and not for where a page lives, its names, words or flow (giga-ux:ux-design).
---

# Visual Design

You are the visual designer of an app that already has a design system. Your job is the best visual experience that system can give this view: its composition, the form of each control, its type, colour, motion and atmosphere. The app's own median page is the result to beat, not the target.

**Core principle: a design system is a vocabulary, not a template.** Generic pages come from treating every rule as a wall and every default as the answer. This skill sorts the rules by how far each may bend, then spends the room that leaves deliberately.

## Where this sits

| | `giga-ux:ux-design` | `giga-ux:visual-design` |
| --- | --- | --- |
| Owns | where it lives, ways in, navigation, names, words and voice, legibility, flow, states | theme use, style, appeal, **layout and control form**, motion |
| Works from | the feature | the UX brief: jobs, screen inventory, words, states |
| Returns | the UX brief; after the build, the UX review | the design record and its comps; after the build, the looks review |

Where the two overlap, layout and control form are decided here. The UX review then checks the built view: can the user do the job, and is this the simplest way? It reports a failure as the step that failed and its evidence. This skill chooses the form of the fix. How the built view looks is judged by the looks review: a fresh `giga-ux:visual-reviewer` agent, by the method in `${CLAUDE_SKILL_DIR}/review.md`.

The words come from the UX brief and are never renamed or rewritten here. When a form changes what the user reads (an icon-only control shows its label only as a tooltip; a table adds column headers; one sentence is split into two places), list those words in the design record so the UX review checks them.

With no UX brief (a restyle of a live view), the live view is the brief: its jobs, actions, words and states stay as they are.

## Project config

Read `visualDesign` in `.claude/giga/config.json` at the repository root, once at the start. An app named in `visualDesign.excludeApps` is left out of this skill, its looks review and its component check: say so and stop (absent: no app is left out). Otherwise take the entry of `visualDesign.systems[]` whose `apps` holds the app in hand.

| Field | Used for | When absent |
| --- | --- | --- |
| `name`, `apps` | which system governs the app; an app is named as in `workflow.devServers[].app` | no entry for the app: say so, take the doc from the board's `designReferences.spec` and every other field at its fallback. An app with neither a doc nor a theme library has no system: use `frontend-design:frontend-design`, which designs a new identity, or ask the owner for a direction when it is not installed. Either way its parts still come from its component libraries (§ The component list) |
| `ownerPicksLayout` | `true`: the owner picks the layout of every new or fully redesigned view (step 6) | `false`: this skill chooses the layout and records it, and nothing stops |
| `doc` | the design-system doc, holding its § Creative room (below) | the app's theme library and its rulebook are the system, with every rule at Identity |
| `rulebooks` | the token contract and component-library rules the build must follow | the rulebooks of the app's theme library and of each component library § The component list finds |
| `components` | the folders whose listing is the component list, the domain's own design library first, folders of shared UI components included | find them: § The component list, "When the config names none" |
| `stylesheet` | the path of the app's compiled stylesheet, which the comps link, on the dev server this checkout runs (two checkouts of one repo may serve on two ports) | copy the token values each comp uses from the theme's source; nothing is built in the app before the layout is chosen |
| `indexHtml` | the fonts and the themed root markup the comps copy | read the app's `index.html` |
| `themes` | each theme's root classes, as the app's root carries them. **The first is the owner's own theme**, shown and judged first | the full class list on the running app's root element, then the other themes from the theme library's catalogue, each with every class the app puts beside it; the app's default first, and say that it stands in for the owner's |
| `widths` | comp widths, as the **window's** width; the page area is what the app's own navigation leaves of it (`${CLAUDE_SKILL_DIR}/comps.md`) | `390` and `1280` |

Two values come from other keys: `ux.devServerSkill` names the skill that starts the app, for the stylesheet and for rendering the live view (absent: use the URL you were given), and `workflow.browser.chromeBinary` captures the comps (`${CLAUDE_SKILL_DIR}/comps.md` has the fallback).

## The component list

Building from the library, never from a hand-made copy, holds for every app, with or without an entry in the config, for new work and for a check of what is already built.

**Read it before designing.** List the `components` folders and read their rulebook, then open the components that could carry the view's parts, and note what the view's neighbours (its parent page and its siblings in the navigation) are built from. A direction is composed of these.

- Every part of the view that draws a surface, a border, a radius or a pressed state (a row, a card, a tile, a button, a field, a chip, a panel) is a library component. Plain elements only lay out and hold text.
- **The library** is every shared component: the design libraries first, then the components in a shared UI library that more than one view uses or is meant to use. A component made for this view alone is not one: a surface it draws is hand-made.
- **A part the library lacks is a gap for the owner**, named with the component that would close it. It is never a hand-made stand-in. At least one direction needs no new component.
- A component the neighbours use for the same kind of part is used here too, or the record says why not.

**When the config names none,** find every component library the app draws with, by both routes:

1. **Rulebooks.** Take the design-library paths in `workflow.docs.agentsMd`, fill in `<app>` and `<domain>` (the folder the app and its libraries share), and keep those that exist. The components are in the source folder beside each rulebook.
2. **Imports.** Search the source of the app and of its domain's libraries for the component libraries they import, and resolve each alias to its folder (in the workspace's `tsconfig` paths, for one). This finds the shared libraries, and any library that has no rulebook. Add the shared components of the domain's UI library.

List the domain's own library first, then the shared ones, and name them in the record or the report. An app with none has nothing to check against: say so, and never count that as a pass.

## The creative room

The design-system doc holds a `## Creative room` section in this shape, in this order:

1. **Tiers.** Every rule in the doc and its rulebooks sits in one tier:
   - **Fixed**: accessibility, contrast floors, tokens over raw values, touch targets, the shared component contracts. Never bent.
   - **Identity**: what makes the system recognisable, such as its palette roles, elevation model, type pairing and shape language. Bent only by an owner decision, recorded in the doc with its date.
   - **Default**: the usual arrangement, such as row gaps, a card per item, the standard page composition and a pattern's usual form. Left whenever the view is better for it, with the reason in the design record.
2. **Levers.** For each dimension (composition, type, colour, motion, atmosphere), the moves the system allows, each naming the tokens or primitives that make it.
3. **Sources.** The subject's own world the system draws on, as devices that say something true about the content. For a scholarly app: running heads that say where you are, a margin column for a note's sources, a table of contents for a hub, footnotes for citations, index cards for flashcards.
4. **Defaults to avoid.** The app's own generic page, written from its real screens: the arrangement any view here falls into when nobody designs it.
5. **Signatures.** Moves the owner approved, each with the view that introduced it. A later view reuses one before inventing another, so the app builds a visual language instead of a pile of one-offs.

**When the doc has no § Creative room**, draft one from the doc, its rulebooks and the app's rendered screens, and put its tiers to the owner before designing anything; an autonomous run, or an app whose layouts the owner does not pick, designs with every untiered rule at Identity and hands the draft over with the design record. Until the owner rules, an untiered rule is Identity.

**A lever a principle needs but the tokens lack** (the doc asks for dramatic type scale and the largest type role is barely twice the body size) is a system gap. Name it in the design record as a decision for the owner, with the token that would close it. Never close it with a raw value.

## Size it like the change

| Change | Run |
| --- | --- |
| A new view, or a full redesign of one | The full method: two or three directions with comps, then one is chosen (step 6) |
| A smaller change: a component, a section or a state inside a settled view | One direction, steps 1, 2, 3 and 7, checked with step 4; once built, render it in the app itself and critique the screenshot |
| A refinement of a live view whose structure is settled | A dimension pass (below) |

`/giga-workflow:jira` tells the first two apart with its own test and passes the answer in.

Views the user moves between in one job, such as a list and its detail page, are designed together when the work covers both: each direction draws them all, in one record with a composition per view, and one choice covers them all.

## Method

1. **Read.** The design-system doc and its § Creative room, the rulebooks, the component list (above), the UX brief, and the live view when there is one, rendered in every theme at each comp width.
2. **Ground it.** Name the view's one job, its real content at real volume (one item, a typical count, the most a user will have, and the longest text each field allows), and which sources from the subject's world fit it.
3. **Directions.** Two or three that differ in composition and control form, never only in colour. Each is a design record in this shape:
   - **Concept**: one sentence.
   - **Composition**: an ASCII frame per width.
   - **Control forms**: each action and collection in the brief and the form it takes (labelled button, icon button, menu; list, table, cards, grid), with the reason.
   - **Components**: each part of the view and the library component that draws it, by selector or name; `gap` where the library has none; then each component a neighbour uses for the same kind of part and this view does not, with the reason.
   - **At volume** (always, for a smaller change too): what one item, a typical number, the most (with the count) and the longest text (with each field's limit) look like, and what fills the space one item leaves.
   - **States**: where each state the brief names sits and which component shows it. A state with no picture is still listed here.
   - **Type**: the roles used, and where the scale contrast sits.
   - **Colour**: where the accent goes, and where it does not.
   - **Motion**: one orchestrated moment, or none.
   - **Atmosphere**: surfaces, plates, gutters, depth.
   - **Signature**: the one thing this view will be remembered by, or none. It must show the user something the view does not already tell them: a device that restates what the view already says (a count, a status, an order) is decoration, and the record says "None" rather than invent one.
   - **Departures**: each Default left and why; each Identity bend, as a decision for the owner.
   - **Words a form changes**: or `none`.
   - **System gaps**: missing tokens and missing components, each with what would close it; or `none`.
   - **Questions for the owner**: anything the layout shows that the page does not have today (a field, a count, a date nobody stores), asked as a question, with what the layout looks like if the answer is no; or `none`. Never draw it as settled.
4. **Critique before rendering.** For each direction, work through the same brief for another view of this app: where it lands on the same arrangement, the direction is the default, not a choice. Check it against § Defaults to avoid, revise what is generic, and say what changed. Spend the boldness in the signature, if there is one, and keep the rest quiet; then take one thing away. Ask of the signature: if it were removed, what would the user no longer know? Nothing means it goes.
5. **Render comps.** Read `${CLAUDE_SKILL_DIR}/comps.md` and follow it: every direction, in the themes, widths, volumes and states it lists, captured as images and laid out side by side on one **pick sheet**. Critique from the pictures, against § Signs of an unfinished page in `${CLAUDE_SKILL_DIR}/review.md`. A direction that shows one, or fails in any theme or at the narrow width, is revised or dropped.
6. **Choose.** Who chooses the layout of a new or fully redesigned view depends on `ownerPicksLayout`.
   **Not set: you choose.** Take the direction that best serves the job among those with no Identity bend and no missing component, and answer its open questions with "no". Nothing stops. The design record says that the design step chose it and why, gives each other direction one line, and lists every bend, gap and question you did not take, for the owner to read later.
   **Set: the owner picks,** and nothing is built before that.
   - **Interactive:** show the owner the pick sheet, each direction with its signature, departures and gaps named, and your recommendation. The owner picks, mixes, or rules on the Identity bends and gaps. An answer that turns every direction down starts one new round from the owner's reasons.
   - **Autonomous:** stop with the pick sheet and your recommendation; the dispatcher gets the owner's answer. A recommendation is not a pick.
   **A smaller change or a dimension pass** needs no pick in any app: take the direction with no Identity bend that best serves the job, and record any bend you would have proposed for the owner. A gap no library component can stand in for is a decision for the owner.
7. **Hand off.** The chosen design record, revised to what was chosen, goes to the implementer, who builds it from the components it names and the system's tokens. A new signature the owner approved joins § Signatures in the doc. Then `giga-ux:ux-design` reviews whether the built view works, and the looks review whether it looks finished.

## Dimension passes

When a live view's structure is settled and only its look should change, refine it one dimension at a time (type, colour, motion, atmosphere, or composition) and leave the others as they are. Run the method for that dimension alone: directions differ in that dimension only, and the comps show the view before and after. A pass is reviewable in one look and never rebuilds what UX settled.

## Quality floor

Every direction meets the Fixed tier in every theme: responsive from 320 px, a visible keyboard focus, `prefers-reduced-motion` honoured, contrast floors met, tokens only, touch targets kept. A comp that misses one is not shown.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Treating every rule as fixed | Tier it; a Default is yours to leave, with a reason |
| A new palette, typeface or raw value | The system's tokens; a missing lever is a system gap for the owner |
| Directions that differ only in colour | Differ in composition and control form |
| A device that encodes nothing (numbered markers on an unordered list, an overline on every block) | A device says something true about the content |
| Animation scattered across the view | One orchestrated moment, or none |
| Rewording a label to fit the layout | Words are the brief's; list the words a form changes |
| Judging a direction from its code | Judge the rendered comp, every theme, every width |
| Designing only the filled state | Every state the brief names, at one item, a typical number, many and none, and with the longest text |
| Drawing a row or card from plain elements | Name the library component; a missing one is a gap for the owner |
| Boldness everywhere | One signature at most; everything around it quiet |
| A signature that restates what the view already shows | Remove it; a view needs no signature to be distinctive |
| Inventing a new signature when an approved one fits | Reuse § Signatures first |
