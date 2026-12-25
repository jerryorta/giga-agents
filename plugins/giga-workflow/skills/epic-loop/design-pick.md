# Step 3b: Wait for a layout pick — detail

Where the app's design system sets `ownerPicksLayout`, a story that adds or fully redesigns a page stops before its plan, with two or three layouts drawn. The owner picks one, and the story is then built from the top. Nothing is built before the pick, so the story leaves no branch and a clean tree. That is why the run can go on in the same checkout, which it cannot after an `AWAITING_ACTOR_TEST` or `NEEDS_HUMAN` stop.

## Show it

Record the story line (2e), then open the pick sheet for the owner (`open "<options>"` on macOS, `xdg-open` on Linux; never `Read` the sheet or its images), queue one notification after 2e's `--clear`, and print the block:

```bash
<notify> '<KEY> · pick a layout — <page name>'
```

```
ABC-125 · waiting for your pick — <ticket summary>

  Layouts:   <visual.options>
  Suggested: <visual.recommended>
  Needs your yes: <each visual.needs line, or "nothing else">

  Answer here ("ABC-125: B"), or:  /giga-workflow:epic-loop <board> --pick ABC-125 "B, with A's header"
  Meanwhile:  <next KEY that does not depend on it | nothing: every story left depends on this page>
```

## Carry on with what does not depend on it

A story may run while another waits only when all of these hold. Check them in 2a, in board order:

1. Its `blocked_by` does not name the waiting story.
2. Its plan file does not name the waiting story: `grep -c '<KEY>'` prints `0`.
3. On an `epic-description` board, it is in the waiting story's wave or an earlier one, and the wave plan does not list it after the waiting story in a `sequential` set.
4. The triage agent (2b) says so. Give it the waiting story's key and plan-file path, and ask for one more line, even under `--skip-triage` or `loop.triage: false`: `DEPENDS: yes — <what>` or `DEPENDS: no`. Yes when the story would edit that page, link to it, or reuse something it introduces.

A story that fails one is passed over, not recorded: it comes back once the pick is built. When none is left, or `maxStories` is reached, stop: print the block again for every waiting story with `Shipped so far this run: <N> stories`, and queue the notification again. When another stop (Step 3, Step 3a) comes first, list the waiting stories under its block.

A waiting story counts toward `maxStories` once, when it stops for its pick, and not again when it is built in the same run. In a run started with `--pick`, it counts as the first.

## Take the answer

The answer comes as `--pick <KEY> "<answer>"`, or in chat while the run goes on. In chat, one waiting story needs no key; with several and no key, ask which.

1. Check that the story is waiting (Step 0's ledger rule).
2. Append the `designPick` line with the owner's own words, or a `designRedraw` line when they turn every layout down. Only the owner's answer is ever written there: never the recommendation, and never on a guess at what they meant.
3. Let the story in flight finish. Then 2a takes this one first. A redraw comes back `AWAITING_DESIGN_PICK` with new layouts.

When another story has stopped the run with uncommitted work, that one goes first: the pre-flight's clean-tree check holds, and the answer is safe in the ledger until then. Say so.
