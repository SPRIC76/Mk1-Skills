# Harness patterns and keep list

Derived from Anthropic's "Unhobbling agent harnesses" (claude.dev, 2026-12-08, read that day) and from its guidance pages on verification, effort and sub-agents. Rewritten as a portable checklist. The article's cost figures come from a small support-desk benchmark its authors built and seeded themselves; treat them as direction, and measure on the owner's own work before keeping a change.

A harness is everything around the model: the instruction files, the tools, the code that starts and stops runs, the sub-agents, the limits. Structure is added to cover a gap in a model. When the model closes the gap, the structure stays behind as cost. The right amount differs by model, so a harness that serves several models needs more than one setting.

## Three groups, nine patterns

| Group | Pattern | What it looks like | Why it no longer fits a frontier model | Fix |
|---|---|---|---|---|
| A. Patching a closed gap | Verification ritual | "double-check", a forced second lookup after each action | The model checks its own work; the ritual buys repeat calls (article: +23% cost, no gain) | Verify finished work once, against stated completion criteria |
| A | Redundant review | A reviewer or evaluator after every stage or tool call | Long tasks hold together now (article: +89% cost, no gain) | One completion check on the finished work; send back specific failures; cap retries |
| A | Reasoning scaffold | Forced thinking tags, a think tool, "write out your reasoning" | Thinking is built in; some requests for visible reasoning are declined | Delete; use the effort setting |
| B. Saying how to solve it | Fixed process | Step lists and hard rules for work the model can judge from context | A rule decided in advance is wrong for the case it did not foresee | Give the goal, the reason and the completion criteria; keep steps only where order or completeness matters |
| B | Narrow tools | Many single-purpose tools, each one action | The tool's author capped what can be done | General tools with simple interfaces (shell, SQL, git); keep a narrow tool that enforces a boundary or that testing shows helps |
| B | Mis-set sub-agents | Required delegation, fixed specialist roles, forced context splits | The model delegates when it pays; a mandate doubles the context and the lookups (article: +55%) | Offer the sub-agent, say when it is worth it, let the agent divide work by the context each part needs |
| C. Hiding or bending signals | Small or hidden budget | A token or spend cap the agent is not told, or one sized for an older model | It is cut off mid-task, or wraps up early (article: 41% against 100% finished) | Show the real limit; say whether to finish quickly or use it; keep the hard cap as a backstop |
| C | No clock | A timeout with no elapsed time the agent can read | It starts work it cannot finish, or stops with time left | Show elapsed time against the limit |
| C | Boosters | IMPORTANT, MUST, CRITICAL, "be extra careful", and lowercase absolutes used for weight ("never", "no exceptions" on preferences) | An uncalibrated effort signal; when everything is absolute the true limits are hidden (article: +11%) | Set effort with the platform's control; raise effort before adding instructions; keep absolutes for true limits |

## Request-building code

For an app or harness that calls a model API, read the code as well as the text. Check each against the platform's current documentation.

| Look for | Why it matters | Fix |
|---|---|---|
| Parameters, headers or response schema keywords the API has retired or never supported | Errors or silent no-ops | Remove, with the retry code around them |
| Thinking or reasoning settings and output-token limits sized for an older model | Cut-off answers or wasted budget | Use the current control; size from real outputs |
| Code that edits or re-orders earlier turns | Breaks preserved reasoning and the prompt cache | Append only |
| Changing text placed ahead of fixed text | Every request misses the cache | Fixed first, changing last |
| User or tool text placed where instructions go | It is obeyed as instruction | Move it to the data position |
| Compaction summaries shown to people | Written for the model, reads as noise | Keep internal |
| A model executing a plan that is already deterministic | A call per step for work a loop does | Count the model call sites; replace with code |
| Specialist sub-agents that repeat each other | Same reading paid twice | One agent, or divide by the context each needs |
| No record of tokens per task | Nothing to compare a change against | Log usage per task |

## What is missing, not what is extra

An unattended run needs a way to say that its environment is broken: a file that is not there, a credential that fails, a tool that returns nothing with no error. Without it the run works around the fault and the user never learns of it. Check that one exists, that the prompt names it, and that someone reads what it collects. Kept reports are evidence for the next audit.

## Outside the instruction file

The rules an agent meets are not all in the file it reads. Check these too; each was found in a real setup whose instruction text had already been audited.

| Where | What it looks like | Why it costs | Fix |
|---|---|---|---|
| Hooks | A hook on the prompt or the stop event (`python scripts/hook_scan.py <root> --home` lists them) | It runs on every turn, whatever the turn is about; three stop hooks are three rituals per reply, and a prompt hook can fire on text the user never wrote (an agent message, a task notice) | Scope it to the work it guards; make it read only the user's own words; keep each misfire as a test case |
| Global set carrying project rules | One product's paths, one tool's manual, one repository's steps in the set every folder loads | Every session pays for it and weighs rules that cannot apply | Move it to that project's file or a skill; leave one pointer line |
| History in a loaded file | A change log or a long header on the copy the host loads | Read every session, tells the agent nothing it acts on | Keep history in version control or a side file |
| Setting against rule | The settings file's default model or effort differs from what the rules say leads | The setting wins silently | Make one follow the other, and say which |
| Start-up notices | Flags, reminders or queue notes printed at session start and never cleared | Old state read as current | Expire or acknowledge them in code |
| Listing size | Hundreds of skills or connectors listed, a handful used | Each name costs tokens every turn and blurs the choice | Switch off what nothing uses |

## After an edit: look for the line that now disagrees

Scoping one rule leaves its older twins standing. A set that says "checked once, when finished" in one line and "play-test every iteration" in another is worse than either alone, because the reader picks one arbitrarily. This happened in the audit this page came from: four contradictions entered with five relaxed lines.

1. For each line changed, search the whole set, and every hook, for the same subject (the noun, the rule's id, its synonyms). Reconcile each hit in the same edit: scope it the same way, or name which line governs.
2. Hand the edited set, with no background, to the smallest model that will load it and ask what it would do in the cases the edit was about. An answer of "unclear" or two different answers is a failing case; edit and ask again until it is clear.
3. Count requirement against requirement too: a brevity rule beside required reply blocks, "smallest change" beside "more than the literal ask". Where both stay, say when each applies.

## Continuity: can each agent read the others without the user carrying it

Where several agents or sessions work for one person, that person becomes the courier the moment one agent says it cannot see another's work. Often it can, and did not look. This happened in the audit this page came from: an agent asked the user to attach another session's findings by hand while its own host offered a tool that lists sessions and reads their transcripts.

1. For each pair of seats that share work, name the channel one uses to read the other: a session list and transcript reader, a message tool, a shared repository, a queue. Try it; a channel that was not tried is not a channel.
2. Before any agent tells the user "I cannot reach that", it searches its full tool list, the deferred and unloaded tools included, for a session, transcript, message or device tool, and tries the nearest fit. A refusal on one route (a folder, a device) says nothing about the others.
3. An ask to the user to carry something between agents names every route that was tried and what each returned. An ask without that list is the defect.

## Keep list

Not every piece of structure is a patch. Keep, however much a pattern matches:

- Required approvals and hard limits: credentials, spend, destructive or irreversible steps, anything public, a host's own permission check.
- Rules that protect meaning and not effort: quoting the user exactly, privacy, what may leave the project.
- Structure that covers a gap the model still has: no memory across sessions (so a status is re-read at its source), no view of another machine, no knowledge of what changed since training.
- Checks that live in code and return a specific failure. These are the completion check the guidance asks for.
- Steps whose order is the point: a lock before a write, a pull before an edit, a backup before a risky change.
- Structure for the weaker models in the same system. A step list that hobbles the strongest model can be what keeps a small one on track. Split the rules by tier instead of loosening them for all.
- A stated preference of the user about how answers look. That is taste, not a patch.

## Triage

One entry per finding: the item; group A, B or C; severity (high: a large cost or a ceiling on what the agent can do; medium; low); the exact text or code with `file:line` and the expected effect on cost, time, accuracy or autonomy; and one action: remove, relax, replace with something lighter, or keep with the reason. Where the item is the owner's own stated rule, quote the rule and bring the change to the user as a choice; do not apply it.

## Measure

A removal is a guess until measured. Run the owner's cases before and after, one change at a time, and compare score and cost. Keep a change when the score holds and the cost falls. Where there are no cases, write three from real past failures first. On Claude Code, the maker's own commands give a second reading to compare with: `/doctor prompt-audit` for instruction files and skills, `/claude-api prompt-audit` and `/claude-api harness-audit` for a custom harness (update Claude Code first; the commands track current guidance).
