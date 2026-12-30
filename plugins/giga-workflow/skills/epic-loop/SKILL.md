---
name: epic-loop
description: "Run an epic board to empty, unattended. A thin in-session orchestrator that spawns one autonomous agent per story — each agent takes a single ticket from To Do all the way to merged on `<git.mainBranch>` — and surfaces to the user only when genuinely stuck, or when a new page waits for the owner to pick its layout. The orchestrator itself does no work beyond picking the next story, spawning, verifying, and recording, which is what lets a multi-day run stay small in context: $ARGUMENTS"
---

Run an epic board to empty, unattended. A thin in-session orchestrator that spawns one autonomous agent per story — each agent takes a single ticket from To Do all the way to merged on `<git.mainBranch>` — and surfaces to the user only when genuinely stuck, or when a new page waits for the owner to pick its layout. The orchestrator itself does no work beyond picking the next story, spawning, verifying, and recording, which is what lets a multi-day run stay small in context: $ARGUMENTS

**Usage:**
- `/giga-workflow:epic-loop <board>` — every To-Do story on the board, until none remain. `--until-empty` says the same thing explicitly.
- `/giga-workflow:epic-loop <board> <N>` — up to N stories, sequentially (`1` runs a single story, then stops and reports).
- `/giga-workflow:epic-loop <board> --dry-run` — resolve the next story and print the exact agent prompt. Spawns nothing.
- `/giga-workflow:epic-loop <board> --skip-triage` — skip the per-story readiness pre-flight.
- `/giga-workflow:epic-loop <board> --model <m>` — override `loop.storyModel` for this run. A story's own `model:` front matter beats both.
- `/giga-workflow:epic-loop <board> --no-ideas` — no story of this run raises new ideas; the reviews still run. Beats the board's `newIdeas`.
- `/giga-workflow:epic-loop <board> --resume "<answer>"` — restart the story that escalated an unresolved decision, with the answer supplied.
- `/giga-workflow:epic-loop <board> --pick <KEY> "<answer>" [N]` — the owner picked a layout for a story that waits for one: build it, then carry on (Step 3b).
- `/giga-workflow:epic-loop <board> --actor-passed [N]` — the paused story's cross-actor test passed: ship and merge it, then carry on until the board is empty. The paused story counts toward `N`, so `--actor-passed 1` ships only it.

**Available boards:** any `epic.<board>.json` under `.claude/giga/` whose `hybridMode` is
`false`, omitted or `"conditional"`. A `"conditional"` board ships every story unattended except one
that needs cross-actor testing, which pauses the run before its PR (Step 3a). A story that adds or
fully redesigns a page of an app whose design system sets `ownerPicksLayout` waits for the owner to pick its layout
before it is built (Step 3b). Pages of every other app are built without a stop.

> **Relationship to the other epic skills.** `/giga-workflow:epic-next` is the interactive single-story flow and
> stays exactly as it is; this skill drives it, through in-session agents that reach the Atlassian
> MCP and `claude-in-chrome`.

## Project config

Repo-specific values come from `.claude/giga/config.json` at the repository root, under `workflow`. Read it once at the start. A missing file or field takes the fallback below, never a guess. The story agents get the same values from this table: their `autonomy-contract.md` points back here.

| Field | Used for | When absent |
| --- | --- | --- |
| `plans.script` | the script behind `board` (Steps 1, 2a, 2b, 4) | stop and say the repo has no `plans.script` in `.claude/giga/config.json` |
| `plans.repo` | the plans repo holding `<board>/<KEY>.md` plan files and the wave plan | stop and say the repo has no `plans.repo` in `.claude/giga/config.json` |
| `git.mainBranch` | the base branch the run starts from and merges to | `main` |
| `git.branchPrefix` | the prefix of a story's feature branch | `feat/` |
| `git.mergeMethod` | how a PR is merged (the `gh pr merge` flag, and the merge the story agent runs) | `squash` |
| `git.hasCI` | whether a side-change PR waits for checks before merging | `false`: merge without waiting on checks |
| `skillsRepo.path` | the skills repo where a skill-only story's commit is verified (Steps 2d, 2d.5) | no skill-only stories: a story with no PR is verified by the board's mode alone |
| `skillsRepo.branch` | the skills repo's live branch that commit must reach on `origin` | `main` |
| `loop.ledgerDir` | the directory holding `<board>.jsonl`, the run's durable state | `~/.claude/epic-loop` |
| `loop.neverUnattended` | the entries a board's `loop.unattendedAllowances` may narrow, checked in Step 0 | nothing to narrow: a board that sets `loop.unattendedAllowances` stops at Step 0 |
| `visualDesign.systems` · `visualDesign.excludeApps` (top level) | which apps' new pages wait for the owner's layout pick (an entry with `ownerPicksLayout: true`), and which apps have no visual design step (Steps 2d.5, 3b) | no page waits for a pick; no app is left out |
| `browser.runProfileLabel` | the browser profile the user connects for the run's browser checks (Step 1.4) | say "the profile you use for this repo" |
| `browser.renderingFiles` | the regex for files that render UI, used by the Step 2d.5 browser check | count every changed file, so a `not-applicable` browser result always stops the run |
| `notify` | the command that queues a desktop notification | send no desktop notification; the printed block is the only signal |
| `epicCloseSkill` | the skill that closes an epic in the cross-board order (Step 4) | skip the epic-close hand-off |

---

## The orchestrator does almost nothing — on purpose

This skill's whole value is what it refuses to do. **As the orchestrator you may only:**

- `Bash` — git status reads, `gh pr view`, `<plans.script>`, ledger appends, opening a pick sheet for the owner (Step 3b)
- `Read` — the board config, the ledger, the epic's wave plan
- `Agent` — spawn story / triage / research agents
- `Write` — the ledger only
- `claude-in-chrome` — the one-time browser connect in Step 1.4, and nothing else

**Side changes the owner asks for mid-run merge inside the loop.** When the owner asks for a process,
skill or tooling change while the run is going, the orchestrator has an `Agent` make it in an isolated
worktree, open the PR, and merge it (`git.mergeMethod`) once its checks pass (with `git.hasCI` false, merge without waiting on checks): verify `state: MERGED`, delete the
remote branch, remove the worktree, then report the merged PR. Run `gh pr merge <n> --<git.mergeMethod>` without
`--delete-branch` (a worktree holds the branch) and delete the remote ref separately with
`gh api -X DELETE`. The PR stays open only when the owner says to open it without merging, or when the
change goes beyond what they asked.

**You must never** read a source file, open a diff, edit anything, run a build or test, or drive a
browser. Every one of those belongs to a spawned agent, whose tool output never enters your context —
only its final report does.

Per story you should accumulate roughly: a ~250-token spawn prompt, a ~200-token JSON report, ~150
tokens of ground-truth output, and one status line. **Under 1k tokens per story.** If you find
yourself reading a component to understand a failure, you have broken the contract — spawn an agent
to do it and take its answer.

## Step 0 — Parse arguments and load state

**First token** is the board (required). If absent, list the available `epic.*.json` boards and stop;
do not default.

Remaining tokens: a bare integer → `maxStories`; the flags above. Default `maxStories` is unbounded,
so the run goes until the board is empty; `--until-empty` is accepted and changes nothing.

Read `.claude/giga/epic.<board>.json`. Bind it as `config`. Missing file → list available
boards and stop.

**Validate `hybridMode`.** It must be `false`, omitted or `"conditional"`; any other value (a legacy
`true`) → stop and point at `/giga-workflow:epic-config <board>` to set `"conditional"`. Bind
`conditional = config.hybridMode === "conditional"`.

**Bind `ideasOff`:** true when `--no-ideas` was passed or `config.newIdeas` is `false` (absent = `true`, ideas on). What it
changes is in `/giga-workflow:jira` § New ideas: on or off. When the run had `--no-ideas`, put it on every
`/giga-workflow:epic-loop` command this run prints for the user, because a new invocation starts without it.

Bind the `config.loop` block, applying these defaults when the field is absent:

| Field | Default | Purpose |
|---|---|---|
| `storyModel` | `opus` | model for the per-story agent; a story's `model:` front matter (`sonnet` / `opus` / `haiku`) beats `--model`, which beats this |
| `triage` | `true` | run the cheap readiness pre-flight |
| `triageModel` | `sonnet` | model for the triage agent |
| `decisionResearchModel` | `opus` | model the story agent's nested research agent uses |
| `designSkills` | `[]` | design authorities for the decision ladder |
| `architectureSkills` | `[]` | state/architecture authorities for the decision ladder |
| `evolutionAudit` | `false` | run `/giga-workflow:epic-evolution-audit` before each ship |
| `maxConsecutiveFailures` | `2` | consecutive non-`SHIPPED` outcomes before escalating |
| `browserVerification` | `false` | story agents check UI changes in Storybook or the running app before shipping (contract §7); the run connects a browser once, in Step 1.4 |
| `browserProfile` | unset | the Chrome profile the run connects in Step 1.4; story agents work in it and never switch |
| `unattendedAllowances` | `[]` | this board's narrowings of `workflow.loop.neverUnattended` (contract §5.1); `[]` = every entry escalates in full |

**`unattendedAllowances`** lets one board do unattended part of what `neverUnattended` hands to a
human, without changing the rule for every board. Each allowance is an object:

| Key | Holds |
|---|---|
| `id` | a short label, unique on the board; the story agent reports it in §8 `allowances` |
| `narrows` | one `workflow.loop.neverUnattended` entry, copied verbatim |
| `allows` | strings: what a story agent on this board may now do unattended, within that entry |
| `stillEscalates` | strings: what within that entry still returns `NEEDS_HUMAN` |

```json
"unattendedAllowances": [
  {
    "id": "deploy-existing-functions",
    "narrows": "anything touching secrets or a prod deploy",
    "allows": ["a production deploy of updates to existing serverless functions, one function at a time, when the story's acceptance needs it, then a check on the live app"],
    "stillEscalates": ["a new public endpoint", "a full deploy", "anything touching secrets"]
  }
]
```

An allowance only narrows the entry it names: what its `allows` items do not name, and whatever its
`stillEscalates` items name, escalates as before. **Validate it here:** every `narrows` must equal a
`neverUnattended` entry exactly, and every `id` must be unique. A mismatch would leave the allowance
silently inert, so stop and point at `/giga-workflow:epic-config <board>` to correct it.

**Read the ledger** at `<loop.ledgerDir>/<board>.jsonl` (create the directory on first write). It
lives outside the repo so it survives sessions and never dirties the tree. The ledger — not this
conversation — is the durable state: after a context compaction, re-read it rather than trusting a
summary.

Line shapes:

```json
{"ts":"2026-08-05T14:22:10Z","type":"story","key":"ABC-123","status":"SHIPPED","pr":962,"branch":"feat/abc-123-short-slug","attempt":1,"summary":"…","blocker":null}
{"ts":"2026-08-05T14:05:02Z","type":"waveOrder","keys":["ABC-123","ABC-124","ABC-125","ABC-126","ABC-127","ABC-128"]}
```

A layout pick (Step 3b) adds the report's `visual` to its `AWAITING_DESIGN_PICK` story line, and the owner's answer is a line of its own: `{"ts":"…","type":"designPick","key":"ABC-125","answer":"B, with A's header"}`. An answer that turns every layout down is a `designRedraw` line of the same shape. **A story waits for a pick** when its last `story` line is `AWAITING_DESIGN_PICK` and neither line follows it.

On a `direct` board, and for a skill-only story, `pr` is `null`, and the summary table's PR column shows the story's short SHA instead.

## Step 1 — Pre-flight, once per run

Run these before the first spawn. Any failure stops the run before a branch exists.

1. **Clean tree** — `git status --porcelain` must be empty. The story agent runs `git checkout <git.mainBranch>`
   and cuts a branch; a dirty tree would be disrupted. Non-empty → surface the paths and stop.
   **Exception:** on `--actor-passed`, the paused story's uncommitted work on its `<git.branchPrefix>` branch is
   expected — Step 3a's resume checks it instead.
2. **GitHub auth** — `gh auth status`. A 403 later is a run-level failure, not a story failure.
3. **Jira reachable** — `python3 <plans.script> board --jql '<config.jql>'`.
4. **Browser connected** (only when `loop.browserVerification` or `loop.browserProfile` is set). This is the run's one interactive
   moment, so it happens here, before anything starts. Every story agent drives the connection made
   here, and none of them may reconnect (contract §7).
   - Load `mcp__claude-in-chrome__tabs_context_mcp` and `mcp__claude-in-chrome__switch_browser` in
     one `ToolSearch`, then call `tabs_context_mcp`.
   - If no browser is selected, or several are connected, call `switch_browser` directly; do not ask
     which one. Say in one line that it is for the run's browser checks, so the user clicks Connect in
     the `loop.browserProfile` profile when set, else the `browser.runProfileLabel` profile. Then call
     `tabs_context_mcp` again.
   - When `loop.browserProfile` is set and the connected browser is not that profile, call
     `switch_browser` so the user connects the named one.
   - Still unconnected → stop. Tell the user to re-run once Chrome is connected, or to set
     `loop.browserVerification: false` to run without browser checks.

⚠️ **An empty board result is ambiguous.** It means either "the epic is finished" or "the scoped Jira
token expired" — an expired token returns nothing rather than an error, which reads as "no stories
found" in every `/epic-*` skill. Before declaring an epic complete, probe with a key that certainly
exists:

```bash
python3 <plans.script> board --jql 'key = <config.epicKey>'
```

Rows back → the board really is empty (Step 4). Nothing back → the token is dead; escalate.

## Step 2 — The loop

Repeat until `maxStories` is reached, the board is empty, or an escalation fires.

### 2a — Pick the next story

**A story whose layout was answered comes first:** one whose `designPick` or `designRedraw` line follows its last `story` line. Its status is In Progress, so the board query below does not return it. While any story waits for a pick, take only a story that does not depend on it (Step 3b).

```bash
python3 <plans.script> board --jql '<config.jql>'
```

- `config.storyOrdering === "jql"` → take the first result.
- `config.storyOrdering === "epic-description"` → order by the epic's wave plan. Use the cached
  `waveOrder` ledger line if present; otherwise read `<plans.repo>/<board>/<config.epicKey>.md`
  **once**, extract the ordered keys, and write a `waveOrder` line. **If the JQL returns a key absent
  from the cache, the wave plan grew** (stories get added mid-epic by design) — re-read the plan file
  once and refresh the cached line.

Once the pick is made, compute the progress counts (below) and print `Working story <done+1> of <total> — <KEY> (<model>)`.

**Story progress.** One call, recomputed fresh every time and never cached (stories are added mid-epic):
`python3 <plans.script> board --jql 'parent = <config.epicKey>'` → `total` = rows, `done` = rows with `category == "Done"`.
Every child issue type (Story and Bug) counts; children moved out of the epic no longer have it as parent and drop out.

Skip any key the ledger records as terminal-non-shipped (`BLOCKED`, or `FAILED` twice). Nothing left
to pick → Step 4, or Step 3b when a story still waits for a pick.

**Cross-epic blockers.** Before spawning, apply `/giga-workflow:epic-next` Step 7.5 to the pick: the `blocked_by` front matter
on the story and on its epic, checked in one `board --jql 'key in (…)'` call. If a blocker is not Done, record
the story `BLOCKED <blocker>` in the ledger and take the next unblocked story. If nothing unblocked remains,
escalate with the redirect line (`/giga-workflow:epic-next <blocker's board>`). An unattended run never works another board's
epic on its own initiative.

**Earlier pick.** In the same pass, note whether the plan file's front matter already carries `designPick:`; Step 2d.5 needs to know it was there before the spawn.

**Per-story model.** Read the plan-file front matter key `model:` in the same pass as `blocked_by` and `loop: manual`. Bind
`storyModel` as the story's `model:`, else `--model`, else `loop.storyModel`; 2c and the `--resume` / `--actor-passed` re-spawns of
that story use it, and its ledger line records `"model":"<m>"`. Only the owner, or `/giga-workflow:epic-plan` when it cuts the story, sets the key,
never the orchestrator. A story fits Sonnet when it follows an established pattern: no new design, no new shared primitive, no
cross-library refactor.

**Manual stories.** A story whose plan-file front matter carries `loop: manual` is the owner's to run by hand
(a prod deploy, a content batch the owner must review before it merges). Read the key in the same pass as
`blocked_by`, and if it is set, stop the run before triage or any spawn (Step 3), with the notification
`'<KEY> · epic loop paused — manual story, run /giga-workflow:epic-next <board> <KEY>'`. Stop rather than skip: later
stories in the wave plan may depend on it. Once it is Done, a fresh `/giga-workflow:epic-loop <board>` carries on.

### 2b — Triage (skip if `--skip-triage` or `loop.triage === false`)

Spawn a cheap `loop.triageModel` agent, read-only, with the ticket key. It reads
`<plans.repo>/<board>/<KEY>.md` and answers one question: is this implementable as
written? It returns `READY` or `BLOCKED` plus one sentence.

`BLOCKED` → record it, skip the story, continue the loop. A ~30s Sonnet check that avoids sinking a
10–20 minute Opus session into an unworkable ticket pays for itself immediately.

Give the triage agent the board's `loop.unattendedAllowances` with the key. A story whose acceptance
needs an action on a `neverUnattended` entry is implementable as written when an allowance covers
that action (contract §5.1), so the agent never returns `BLOCKED` for it. Whatever the allowances
leave out is the story agent's to escalate under contract §5, not a triage verdict.

**The triage agent also answers a size question**, read from the acceptance criteria, not the title:
`SIZE: one job` or `SIZE: multi-job — <job 1> | <job 2> [| …]`. A job is a distinct user goal worth
shipping on its own. A single flow with several steps is one job, and so are a story's states (empty,
error) and its role variants. Flag multi-job only when the jobs could ship separately, or when their
changes form disjoint slices that share no files. Record the answer on the story's ledger line as
`"size":"one"` or `"size":"multi"`. The size check runs only when triage runs; `--skip-triage` skips it.

`multi-job` → stop the run (Step 3) before spawning, with the notification
`'<KEY> · epic loop paused — multi-job story, split?'`, and print the jobs with two lines:
`keep as one: /giga-workflow:epic-loop <board> --resume "keep"` and `split: /giga-workflow:epic-plan <board>`. A `--resume "keep"`
spawns the story normally. The orchestrator never cuts or edits stories itself. It pauses rather than
skips because splitting is the owner's call, and every story pays a fixed per-story cost (setup, gate,
UX review, browser, ship), so a split is not free.

**On a `conditional` board the triage agent also marks cross-actor need**, and that half runs even
under `--skip-triage`. It reads the contract's §7.5 rule and answers `CROSS_ACTOR: yes — <scenario>`
or `CROSS_ACTOR: no — <reason>`. A `crossActor:` key in the story file's front matter decides
outright: `false` means no, and `true` or a scenario string means yes. When the key is present, the
triage agent reports it instead of judging. Bind the answer as `needsActor`, record it on the
story's ledger line, and print one line: `<KEY> · cross-actor: yes — <scenario>` or
`<KEY> · cross-actor: no`.

### 2c — Spawn the story agent

`Agent`, `subagent_type: "general-purpose"`, `model: storyModel` (per-story model, above).

⚠️ **Do not pass `name`.** A named agent delivers its result through the mailbox, so its final text —
the §8 JSON report — never returns to the `Agent` call, and the orchestrator is left reconstructing
the outcome from git alone. Spawned unnamed, the report comes back synchronously as the tool result,
which is where every check below expects it. (A named story agent can ship and go idle without the
orchestrator ever seeing its report.)

Keep the prompt this small — the contract file carries the weight, and it never enters your context:

> Read `${CLAUDE_SKILL_DIR}/autonomy-contract.md` in full and follow it verbatim. You are the
> story agent for board `<board>`, story `<KEY>` — `<summary>`.
>
> Execute the chain: `/giga-workflow:epic-next <board> <KEY>` → implement via `/giga-workflow:jira` (Phase 6 gate green, Phase 6.5 UX review and Phase 6.6 looks review passed, Phase 6.7 settled tests green)
> → *(when `loop.evolutionAudit`)* `/giga-workflow:epic-evolution-audit` → `/giga-workflow:epic-story-complete --yes --merge`.
>
> End your turn with the §8 fenced JSON report and nothing after it.

Never restate the board's `loop.unattendedAllowances` in the prompt: contract §5.1 has the agent read
them from the board config.

On a board with `config.mergeMode === "direct"` the chain is the same: `--merge` has no effect there, and
`/giga-workflow:epic-story-complete --yes` fast-forwards `<git.mainBranch>` to the story and pushes it.

When `ideasOff`, append: *"Ideas are off for this run: follow `/giga-workflow:jira` § New ideas: on or off, and
report `ideas: 0`."*

On `--resume`, append: *"A previous attempt escalated this decision: `<question>`. The answer is:
`<answer>`. Adopt it and proceed — do not re-open it."*

On a story whose layout was picked, append: *"The owner picked this story's layout: `<answer>`. Record it and build
it (contract §7.6); do not re-open it."* On a `designRedraw`: *"The owner turned every layout down: `<answer>`. Draw new
ones from that and stop again (contract §7.6)."* Either way it was triaged before it paused, so skip 2b and take `needsActor` from
its ledger line.

On a `conditional` board, append one of:
- `needsActor` yes: *"This story needs cross-actor testing (contract §7.5): `<scenario>`. Stop before
  `/giga-workflow:epic-story-complete` and return `AWAITING_ACTOR_TEST`."*
- `needsActor` no: *"Triage found no cross-actor need. Apply contract §7.5 to your diff before
  shipping; upgrade the story if it does need it."*

`--dry-run` → print this prompt and stop without spawning.

### 2d — Verify ground truth

**Never trust the report alone.** Both documented failure modes of the previous runner were
report-versus-reality mismatches — a shipped story reported as failed, and a story reported as
progressing that had never committed. Two cheap commands settle it:

```bash
git status --porcelain; git branch --show-current
gh pr view <pr> --json state,mergedAt --jq '{state,mergedAt}'
```

On a direct board there is no PR; the second command is
`git fetch -q origin && git log origin/<git.mainBranch> --oneline -E --grep '<KEY>([^0-9]|$)'`.
A report with `pr: null` on any board may be a skill-only story; check the skills repo too:
`git -C <skillsRepo.path> fetch -q origin <skillsRepo.branch> && git -C <skillsRepo.path> log origin/<skillsRepo.branch> --oneline -E --grep '<KEY>([^0-9]|$)'`,
and the ticket's status with `python3 <plans.script> board --jql 'key = <KEY>'`.

| Ground truth | Reading |
|---|---|
| Clean tree, on `<git.mainBranch>`, PR `MERGED` | genuinely `SHIPPED`, whatever the report said |
| Direct board: clean tree, on `<git.mainBranch>`, the story's commit on `origin/<git.mainBranch>`, no PR | genuinely `SHIPPED`, whatever the report said |
| Skill-only story, any board: clean tree, on `<git.mainBranch>`, no PR, the story's `<KEY>` commit on the skills repo's `origin/<skillsRepo.branch>`, ticket Done | genuinely `SHIPPED`, whatever the report said |
| Non-empty tree on a `<git.branchPrefix>` branch | implemented but never shipped — recoverable; treat as `FAILED` with that note, and let the retry run `/giga-workflow:epic-story-complete --yes --merge` on the existing diff rather than redoing the work |
| PR `OPEN` and tree clean | `PR_OPEN_UNMERGED` — the merge is what failed, not the story |
| Report says `AWAITING_ACTOR_TEST`, non-empty tree on its `<git.branchPrefix>` branch, no PR | genuinely `AWAITING_ACTOR_TEST` |
| Report says `AWAITING_DESIGN_PICK`, clean tree, no `<git.branchPrefix><key-lower>-*` branch, the pick sheet exists, and the story's plan file has `## Design options` | genuinely `AWAITING_DESIGN_PICK`; anything missing → `FAILED` with that note |
| Report says `SHIPPED` but no PR exists (on a direct board: the story's commit is not on `origin/<git.mainBranch>`), and it is not a shipped skill-only story (row above) | `FAILED`; trust the filesystem over the prose |

### 2d.5 — Decision-adherence check

Ground truth (2d) proves the story *shipped*. It cannot see whether the story shipped the *right*
thing — that is what this check is for, and it is the only safeguard standing between an unattended
merge and a decision nobody sanctioned.

Read the report's `decisions[]`, `reviews[]`, `allowances[]`, `visual` and, when `loop.browserVerification` is set, `browser`.
On an `AWAITING_DESIGN_PICK` report nothing is built, so check only the `decisions[]` and `allowances[]` rows.
**Hard-stop the run (Step 3) on any of:**

| Condition | Why it stops the run |
|---|---|
| a `decisions[]` entry with `confidence: "CLEAR"` where `implemented` ≠ `recommended` (exact string comparison — the contract requires a followed recommendation be copied verbatim) | contract §6.4 override — the agent commissioned a verdict and shipped against it |
| a `reviews[]` entry with `returned_before_ship: false` | contract §6.5 — a review that landed after the merge gated nothing |
| a `decisions[]` entry with `confidence: "CLEAR"` and no `evidence` | an unfalsifiable claim of precedent |
| `browserVerification` set, and `browser` missing or its `result` is not `pass` / `not-applicable` | contract §7: a UI change shipped without being looked at |
| `browserVerification` set, `result: "not-applicable"`, and the PR touched a rendering file | contract §7: `not-applicable` is only for diffs with no rendered surface |
| `conditional`, `needsActor` yes, and the story came back `SHIPPED` | contract §7.5: a story that needed a second persona merged without one |
| an `allowances[]` entry whose `id` is not in `loop.unattendedAllowances`, or with no `evidence` | contract §5.1: a `neverUnattended` action ran under an allowance the board does not grant, or with nothing to check it by |
| `SHIPPED` with `visual` missing, its `size` not `page`, `change` or `none`, or its `apps` missing or empty on a `page` or `change` | contract §8: nobody can tell whether a page was built, or whose |
| `SHIPPED`, `visual.size: "page"`, an app in `visual.apps` whose `visualDesign.systems[]` entry has `ownerPicksLayout: true` (read the config, not the report), and neither a `designPick` ledger line for the story nor an earlier `designPick:` noted in 2a | contract §7.6: a new page shipped without the owner's pick. The report's own `pick` is not evidence |
| `SHIPPED`, `visual.size` is `page` or `change`, and `looksReview` is not `ship` | contract §6.5: it shipped without a passed looks review |
| `SHIPPED`, `visual.size` is not `page`, the PR changed a file in `config.routingFiles`, and `visual.why` does not say what the route change was | a new route is the usual sign of a new page |

The rendering-file test is one ground-truth command. It counts the files, not their contents, so it
is not a diff read:

```bash
gh pr view <pr> --json files --jq '[.files[].path | select(test("<browser.renderingFiles>"))] | length'
```

On a direct board, count the story's commits on `<git.mainBranch>` instead:
`git log origin/<git.mainBranch> -E --grep '<KEY>([^0-9]|$)' --name-only --format= | sort -u | grep -cE '<browser.renderingFiles>'`.
For a skill-only story, run that count with `git -C <skillsRepo.path>` against `origin/<skillsRepo.branch>`.

**Exempt: the conventional-commit type.** A `decisions[]` entry whose subject is the commit type
(`feat` vs `fix` vs `chore`) never trips this check, at any confidence. It changes no shipped
behavior, and halting a multi-day unattended run over a commit-message prefix is pure cost, even with stories still queued. Story agents are told to take
the recommended type and not to record it as a decision at all (contract §6.4); if one records it
anyway, skip the entry and audit the rest. Every other trigger stands as written.

This is a **string comparison over the report**, not a code review — you still never read the diff.
Quote both values in the escalation so the user can rule in one line.

The bluntness is deliberate and worth keeping: it is what caught a real override, where the
agent's own research returned `CLEAR` for 1-based numbers and base-26 letters merged anyway. Resist
widening the exemption list by judging severity case by case — that judgement is the thing this
check exists to remove. A new exemption is a decision for the user, not for the orchestrator.

⚠️ **A hard-stop here fires *after* the merge has already landed** — the story agent owns the whole
chain, so by the time its report is in hand the code is on `<git.mainBranch>`. The stop protects the *next*
story, and surfaces this one for a corrective follow-up. It is not a merge gate, and describing it
as one would be wrong.

### 2e — Record, and stay quiet

Append one `story` line to the ledger with the resolved (not merely reported) status. When the report
lists allowances, add their ids as `"allowances":["<id>"]`, so the owner can audit what ran under each.

On an `AWAITING_ACTOR_TEST` line, add the report's `visual`: the resumed agent only ships, so Step 3a checks this one.

When the report's `ownerWarnings` is not empty, add it to the line as `"ownerWarnings"` and print each one now, as
`<KEY> · needs your attention — <warning>`. Step 4 prints them again.

Then recompute the progress counts as in 2a, after the ground-truth check has confirmed the ticket reached Done, and print
`<done> of <total> stories complete`.

Then `<notify> --clear` (with no `notify`, skip the notification handoff throughout). Inner skills queue a desktop notification on story
completion; across an unattended run that would ping the user on every iteration. The orchestrator
owns the notification handoff and fires on escalation, on run completion, and when a story starts to wait for a layout pick (Step 3b).

### 2f — Decide

| Resolved status | Action |
|---|---|
| `SHIPPED` | Next story. |
| `FAILED`, first attempt | Retry **once**, re-spawning with the `blocker` text appended to the prompt. |
| `FAILED`, second attempt | Record, skip to the next story. |
| `BLOCKED` | Record, skip to the next story. |
| `PR_OPEN_UNMERGED` | Record. If the block was `DIRTY` (conflict), escalate; otherwise skip on. |
| `NEEDS_HUMAN` | Escalate (Step 3). |
| `AWAITING_DESIGN_PICK` | Show the layouts and carry on with what does not depend on them (Step 3b). |
| `AWAITING_ACTOR_TEST` | Pause (Step 3a). The run stops here, so no later story is built on unverified work. |

**One bad ticket must not halt a three-day run** — that is why `BLOCKED` and exhausted `FAILED` skip
rather than stop. Systemic breakage is caught by the consecutive-failure trigger instead.

## Step 3 — Escalate: the "truly stuck" set

Stop the loop, queue one notification, print a compact block, and hand back to the user.

```bash
<notify> '<KEY> · epic loop paused, needs you — <short reason>'
```

Body format is `<KEY> · <task>` — lead with the Jira key (it already encodes the board). Never put the
repo name or path in the body; the global Stop hook stamps both from the session cwd. Ignore a write
failure; never let a notification block the report.

Triggers:

- a `NEEDS_HUMAN` report, or anything in the contract's §5 escalate list. A `blocker` of
  `browser not connected` means the Step 1.4 connection dropped mid-run. Say so plainly, so the user
  reconnects Chrome before resuming.
- a **decision-adherence failure** from Step 2d.5 — a `CLEAR` verdict overridden, or a review that
  returned after the ship
- **a missing or unparseable §8 report** — the orchestrator cannot run 2d.5 blind, and a story whose
  decisions cannot be audited is exactly the one not to build more stories on top of
- **auth failure** — the Jira token expired, or `gh` returned 403
- an **unexpected dirty tree** at the top of an iteration (something outside the loop wrote to the repo)
- **`loop.maxConsecutiveFailures` consecutive** non-`SHIPPED` outcomes — that is systemic, not
  story-specific, and burning further Opus sessions on it is waste. A story waiting for a layout pick
  neither counts nor resets the count
- a PR in `DIRTY` (real merge conflict)
- the next story is marked `loop: manual` (Step 2a); print its key and the `/giga-workflow:epic-next <board> <KEY>`
  line, and nothing was built for it
- a triage `SIZE: multi-job` flag (Step 2b)

### The decision fork — designed to be answered in one line

When `NEEDS_HUMAN` carries a `decisions[]` entry the ladder could not settle, print it in full:

```
ABC-123 · epic loop paused — unresolved decision

  Story:    ABC-123 — <summary>
  Branch:   feat/abc-123-short-slug (work in place, uncommitted)

  Question: <the fork, one line>
  Options:  A — <option>
            B — <option>
  Ruled out: <what the design skills and the tier 1-3 search eliminated, and why>

  Answer in one line, then:  /giga-workflow:epic-loop <board> --resume "<your answer>"
  Shipped so far this run:   <N> stories
```

The point is that the user answers a question, not re-derives a story. The branch and its work stay
exactly where the agent left them.

## Step 3a — Pause for cross-actor testing, then resume

An `AWAITING_ACTOR_TEST` story is finished but unshipped. Stop the loop and queue one notification:

```bash
<notify> '<KEY> · epic loop paused for cross-actor test'
```

Then print:

```
ABC-123 · epic loop paused — cross-actor test

  Story:     ABC-123 — <ticket summary>
  Branch:    feat/abc-123-short-slug (gate green, uncommitted)
  Scenario:  <crossActor.scenario>

  Test it:   /giga-workflow:epic-cross-actor-test <board> "<scenario>"
  Passed:    /giga-workflow:epic-loop <board> --actor-passed <stories left in this run, counting this one>
  Shipped so far this run:   <N> stories
```

On an unbounded run, the `Passed` line is a bare `/giga-workflow:epic-loop <board> --actor-passed`.

When `config.crossActor` is absent, the board has no personas for `/giga-workflow:epic-cross-actor-test`. Replace the
`Test it` line with `Test it:   by hand, signed in as each persona the scenario names`.

A finding in the test is fixed in place on the same branch (actor testing finds *and* fixes). The
fix rides into the same PR.

**Resume (`--actor-passed`).** Take the last `story` ledger line for the board. It must be
`AWAITING_ACTOR_TEST`, and `git branch --show-current` must be that line's branch. Otherwise stop and
say which one is wrong. Then spawn one unnamed `general-purpose` agent at `loop.storyModel`:

> Read `${CLAUDE_SKILL_DIR}/autonomy-contract.md` in full and follow it verbatim. You are the
> story agent for board `<board>`, story `<KEY>`. Its cross-actor test passed and the work is on
> `<branch>`, uncommitted. Re-run the `/giga-workflow:jira` Phase 6 gate if the tree changed since the pause, then
> run `/giga-workflow:epic-story-complete --yes --merge`. Report `crossActor.needed: true`,
> `source: "triage"`. End with the §8 fenced JSON report and nothing after it.

When `ideasOff`, append 2c's ideas-off line.

Run 2d and 2d.5 on its report. Skip the `needsActor` row of 2d.5, because the test was run, and check the `visual` rows on the paused line's `visual`. Record the
result, then continue the loop at 2a with the remaining `maxStories`.

## Step 3b — Wait for a layout pick

**When a story comes back `AWAITING_DESIGN_PICK`, when `--pick` was passed, when the owner answers a waiting
pick in chat, or when 2a looks for a story while one waits:** read `${CLAUDE_SKILL_DIR}/design-pick.md` and follow it.

## Step 4 — Board empty, or `maxStories` reached

Never print the completion message while a story waits for a layout pick: that is a stop (Step 3b).

Print `config.completionMessage` (board empty) or a stop-reason line, then a table built from this
run's ledger lines:

```
Epic loop — <config.name> (<config.epicKey>) — <done> of <total> stories complete

| # | Ticket | Status  | PR   | Summary |
|---|--------|---------|------|---------|
| 1 | ABC-123 | SHIPPED | #962 | …       |
| 2 | ABC-124 | BLOCKED | —    | …       |

Shipped <N> · blocked <M> · failed <K>     Ledger: <loop.ledgerDir>/<board>.jsonl
```

Under the table, print every `ownerWarnings` entry of the run's ledger lines, with its key; print nothing when there are none.

The header counts are recomputed fresh as in 2a. When the board is empty, count the epic's open children
(`python3 <plans.script> board --jql 'parent = <config.epicKey> AND statusCategory != Done'`). If the result is `[]`, invoke
`/<epicCloseSkill> closed <config.epicKey>` and print its block under the table. It is idempotent, so it is safe even if
the last story's cleanup already ran it. Then print `Review: /giga-workflow:epic-review <config.epicKey> — before /giga-workflow:epic-plan <NEXT-KEY>`;
the loop never runs the review itself, because the owner decides what it finds. Leave the `Review:` line out when
`config.newIdeas` is `false`.

Check for a dev server or Storybook still listening from this checkout; if one is, report its port and pid
as a leak for the owner to stop (or `/giga-workflow:clean-exit`), not a normal state.

Queue one completion notification:
`<notify> '<board> · epic loop complete — <N> stories shipped'`.
When the epic closed, append ` · plan <NEXT-KEY>` to that message.

## Error handling

- **Board config missing / no board given** → list available boards, stop.
- **`hybridMode` other than `false` / omitted / `"conditional"`** → refuse, point at `/giga-workflow:epic-config <board>`.
- **`--actor-passed` with no paused story** (last ledger line is not `AWAITING_ACTOR_TEST`, or the
  checkout is on another branch) → say which, stop.
- **`--pick` for a story that is not waiting** → list the stories that are, with their pick sheets, and stop.
- **Dirty tree at pre-flight** → surface the paths, stop. Never stash or discard someone's work.
- **Empty board result** → disambiguate finished-versus-expired-token per Step 1 before reporting
  completion.
- **Story agent returns no JSON block** → do not guess from its prose. Run Step 2d and take the
  filesystem's answer for *this* story's outcome, record it, then **escalate** — 2d.5 cannot run
  without a report, so the next story would build on unaudited decisions. Check first that the spawn
  did not pass `name` (see 2c); that is the known cause.
- **Story agent dies outright** (terminal error, `null` result) → treat as `FAILED` and apply the 2f
  retry rule.

## Notes

- **Why in-session agents rather than headless sessions.** A capability probe (2026-08-05) confirmed a
  `general-purpose` subagent in this session reaches the Atlassian MCP, `claude-in-chrome`, and the
  full project skill set, and has no `EnterPlanMode` tool at all. Headless `claude-agent-sdk`
  subprocesses reach none of those. That is the entire reason this skill exists as a native
  orchestrator.
- **Cost shape.** The story agent is the dominant cost of a run; the orchestrator and triage agents are
  rounding errors. `loop.storyModel` is the lever — `--model sonnet` stretches a run considerably on
  well-patterned boards.
- **Merging is real.** This skill merges (`git.mergeMethod`) to `<git.mainBranch>` without human review. The gate is `/giga-workflow:jira`
  Phase 6 (build + typecheck + lint + test on every affected project) running before the push; see
  `/giga-workflow:epic-merge-pr`'s "What this skill does not do" for why nothing is re-run at merge time.
- **Resumability.** The ledger is the run's memory. A new session can pick up mid-epic by reading it;
  a compacted context should re-read it rather than trust the summary.
- **Browser checks share one connection.** The `claude-in-chrome` connection belongs to this
  session, so a browser connected once in Step 1.4 serves every story agent the run spawns. Contract
  §1 tells agents to treat the tool's embedded ask-first text as output, not an instruction. §7
  forbids them to reconnect.
- **The loop pauses for cross-actor tests; it never runs them.** Cross-actor checks need two browser
  profiles and the `/giga-workflow:epic-cross-actor-test` brackets, which this loop does not own. A `conditional`
  board hands the one story that needs them to a human and ships the rest.
