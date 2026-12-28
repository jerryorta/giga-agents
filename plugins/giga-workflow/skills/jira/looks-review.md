# Phase 6.6: Looks Review — detail

## Before you dispatch

1. **Size the diff again** with `design-record.md` § Size it. A story sized `change` that built a page: where the page's app has `ownerPicksLayout`, it has skipped the owner's pick, so stop and put it to the owner (autonomous: `NEEDS_HUMAN`), and never review it through. Anywhere else, its size is `page` from here on: say so in the plan file and the report, and have it reviewed as one.
2. **Make every volume reachable:** one item, a typical number, many, and empty, for each collection on the page, and one item with every text field at its limit. Read each limit from the code (the maximum length, or "none"; then use a long real example), and list them. The build makes these items as part of the story: missing ones are made now, before the reviewer starts, not after it answers `Owed`. Use test people, seeded data or a local environment, and note how to reach each. Never write to live data for this; a volume you cannot reach is handed over as such, and comes back `owed`.

## Dispatch

**One** `giga-ux:visual-reviewer` agent, for a page and for a change; pass no `model`. Run it after `giga-ux:ux-reviewer` has returned, because the two share one browser connection. Hand it the design record and its images, the routes on each shell, the app and port and that the server is already running, how to reach each volume and state, each field's limit, and any change the owner made to the record. Do not hand it the rest of the plan, the diff or your own opinion of the page.

## How it fits with the UX review

| Question | Decided by |
| --- | --- |
| Can the user do the job; are the words, places, order and flow right | `giga-ux:ux-reviewer` |
| Does it look finished; does it match the design record; is it built from the library | `giga-ux:visual-reviewer` |
| Contrast, touch targets, layout that breaks at a width | either; the same defect from both is one finding |

Where they meet on one element:

- **A task that fails must change.** The UX review says the step fails, the design record gives way, and `giga-ux:visual-design` picks a form that passes, inside the chosen direction.
- **A looks finding never costs a word, an item, a control or a state** of the UX brief.
- **The chosen layout is not a UX finding** unless a step fails on it.
- When no form satisfies both, that is a question for the owner, not a third opinion.

## One fix round, for both

1. Hold every fix until both reviewers have reported. `Owed` from either: render what is named and send that reviewer back to it. This is not a fix round. What a `Revise` lists as owed is rendered too, and seen in step 3's re-review; something still owed stops the story like a second failing review.
2. Copy the screenshot of each looks fail to the story's `design/` folder (`design-record.md` § A page), because the reviewer's own copies end with the session. Merge the `story` findings into one list. Fix them all in **one** round with 5c's rules: the UX fails and the looks fails, and with them every severity-1 and polish finding. The round never touches what the story did not build.
3. Re-run Phase 6. Then re-dispatch each reviewer that had a fail, on its fails, on what it was still owed and on what the round changed. When the round changed the layout of a step the UX review had passed, or the look of a part the looks review had passed, that reviewer checks that too.
4. A reviewer that still fails, or either Outcome `Stop for the owner`, stops the story: interactive, put it to the user with both screenshots (before and after the round) and your recommendation; autonomous, return `NEEDS_HUMAN` with it in `decisions[]`. There is no third round.

With no fail from either, fix the severity-1 and polish findings in place and re-run Phase 6; the UX review is not repeated.

`existing` findings take the same path as the UX review's: a decision under § Discrepancies not fixed here, and the Idea Board only through its § Entry threshold. With ideas off (`SKILL.md` § New ideas: on or off), tell the reviewer so when you dispatch it, and nothing reaches the board.

## Nothing ships unseen

A change to what the page shows, made after the looks reviewer's last verdict and for any reason (a polish finding, a UX fix, a red gate), goes back to that reviewer before the ship. Continue the same agent, or dispatch a new one, with what changed and where: it looks at that only, in the combinations it touches.

- **This look is not a fix round.** Polish it finds is recorded as not fixed, so the looks end.
- **A fail** goes into the one fix round when that has not run; otherwise it stops the story as in step 4.
