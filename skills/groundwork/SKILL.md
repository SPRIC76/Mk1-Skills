---
name: groundwork
description: >-
  Groundwork turns a task into a planned workflow before anything is built: prior
  art, branches, and a failing check on each branch. Use when a task has more
  than one step, when work is handed to other agents, or when the user says Groundwork.
  Not for doing the task.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; scripts need Python 3.10+ and nothing else
  optional_dependency: "a typed-decision client with route and review templates, for the readings at steps 4 and 7; without it the steps run as before"
---

# Plan first, then build

Plans and researches a task before anything is built.

Nothing is built, run or shipped until its plan exists and passes. The first attempt
starts where the best existing work already is, not from a blank page.

## Any agent, any workflow

This folder is a skill in the Agent Skills format. `scripts/plan_check.py` needs Python
3.10+ and nothing else. Every neighbor named below is optional.

## In the chain

- **Calls:** an advisor before the plan locks; the exact docs of a pinned library;
  a state diagram when a branch has races or ordering.
- **Hands off to:** a verification step, which grades each branch's result. This skill never says done.
- **Asks (optional):** the typed-decision client named in the metadata, for the owner pick
  at step 4 and the review call at step 7. Its reading is logged beside the coordinator's
  call and never replaces it until the person's labels show it at least as right.

## The loop

Copy this checklist into your progress and tick it off:

```
- [ ] 1 Goal in the asker's words, with a Bar that can be checked
- [ ] 2 Prior art researched without asking the person: the notes first, then who already
        reaches the best result; every source built on was opened; adopt, adapt or skip
- [ ] 2a Media work: how it is made in the product, existing assets (with license) and
        references from the product and real life, before anything is made
- [ ] 3 Branches: one concern each, in dependency order, parallel where independent
- [ ] 4 Each branch: prerequisites, method (cites prior art), resources, check, owner
- [ ] 5 plan_check.py passes; advisor consulted; plan locked
- [ ] 6 A branch starts only when plan_check.py --ready <B> passes
- [ ] 7 Each result reviewed in the Review log: accept, calibrate, retask or re-plan
- [ ] 8 Stop at the Bar (then keep improving) or at a gate; never disguise a gap
```

1. **Goal.** Quote the ask with its time and place. Write the `Bar:`, the observable that
   shows it is met. Name the gates that wait on a person (spend, keys, private data, a
   public face).
2. **Research the prior art in depth, without asking the person.** This step is never
   optional and never waits for them to request it. First ask the notes already kept on
   the subject (a row whose source is a `knowledge/`, `wiki/` or `notes/` page, or
   `- Own notes: none kept on this machine`). Then find what already gets the best result
   from the first attempt: established standards, proven methods, leading open-source
   projects, official docs, current papers. Take the latest proven form, never last
   year's. Each row carries its source, the version or date, whether you `read` it or saw
   only a `summary`, and a verdict: `adopt`, `adapt` or `skip`, with the reason. A source
   you adopt or adapt must have been read: a search result's summary is a lead, not a
   foundation. Reinventing what exists is a finding, not a plan.

   **Prove each source was opened.** Saying `read` is not enough. For every row marked
   `read`, open the source with the script and quote it:
   ```bash
   python scripts/research_evidence.py --open <URL or file> --find <a word>
   python scripts/research_evidence.py --row P2 <URL or file> --quote "<what it says, word for word>"
   ```
   `--open` fetches the source itself and keeps its text; read that kept file, never a
   search tool's summary of the page. `--row` prints the row for `## Evidence` only when
   the quote (40 to 400 characters, six words or more) is in the source word for word.
   A quote the source does not say is refused, so a row cannot claim a source that was
   never fetched. The bound: it proves the source was opened and the quote is real,
   never that it was understood.

   **Work that makes media** (art, animation, effects, textures, gear, sound, models)
   adds `## Existing assets`: learn how such work is made and applied in the product
   itself, then gather what already exists, both assets that can be used and references to
   study, from the product and from real life (footage, photographs). Each row names where
   it is, its license (or `reference only`), and `use`, `reference` or `skip` with the
   reason. An asset is used only under a license that allows it; nothing is made that
   already exists and may be used.

   **Reuse.** The Goal's `Reuse:` line answers whether this workflow will recur. When it
   will, name a working skill (`skill <working name>: what it would do again`) and build
   it in the same pass with the skill-making tool at hand; its final name is the person's
   pick. Otherwise `none: why`.
3. **Branch.** Split the task into branches, one concern each. Order them by dependency
   and mark which can run in parallel.
4. **Fill every branch.** Prerequisites as tick boxes (inputs, access, decisions, pins,
   data). The method, citing a prior-art row. Resources: data assets, blueprints,
   templates, and the nearest example in the codebase by path:line. The check that can
   fail it. The owner. Where the decision client is present, put the owner pick to it
   (its route template): its side readings flag a branch that
   needs the person's own machine, touches a public face, turns on a creative call, or
   needs a key or spend, and those belong in the branch's prerequisites or gates.
5. **Lock.** Run the check, then ask the advisor, then lock:
   ```bash
   python scripts/plan_check.py PLAN.md
   ```
   It ends in a `RESULT:` line. Exit 0 passes, 1 is a finding, 2 means it could not run.
   It checks each quote against the text at hand (this machine's kept copy, or a file
   under `--root`); `--strict-evidence` fails a quote it cannot check here.
   Once it passes, keep the research for next time:
   ```bash
   python scripts/plan_check.py PLAN.md --capture <the notes' inbox folder>
   ```
   The next plan on the subject finds it at step 2, so research compounds.
6. **Start a branch only when it is ready:**
   ```bash
   python scripts/plan_check.py PLAN.md --ready B2
   ```
   Any open prerequisite fails it. Fill the prerequisite; do not start around it.
7. **Coordinate.** Whoever handed out the branches keeps them scaffolded: the brief to
   each owner carries its slice of the plan; each result comes back to the coordinator,
   is checked against its `Check:`, and gets one Review log line with the call: accept,
   calibrate (adjust the method or the brief), retask (send it back or to a stronger
   owner), or re-plan (the plan was wrong; change it first). A branch marked done with no
   review line fails the check. Where the decision client is present, ask it the same call
   (its review template, with the branch's check and result
   inlined) and add its reading to the Review log line, `Decision: <call> <confidence>
   <id>`, so the person can later label the id and the readings earn their way to a gate.
8. **Stop** at the Bar, or at a gate. A gap that cannot close goes to the person, named.

The plan format is `templates/PLAN.md`. Keep the plan file beside the work it plans.

## Before every prompt (optional hook)

`scripts/research_first.py` is a per-prompt hook for hosts that have one (Claude Code:
`UserPromptSubmit`). When a prompt asks for something to be built or made it adds a short
note that step 2 comes first, so the person never has to ask. The note asks for a written
plan and `plan_check.py` only when the work is complex or multi-step; a small job just gets
done once the research is in, and helpers are offered, never required. It only prints; it never
blocks, edits or reaches the network. Installing it changes the person's settings, so it
is theirs to do: `scripts/install_research_first.ps1` is their one Run on Windows (it copies
the settings first, adds the one entry, tests it and ends in a RESULT line). An agent
never runs it against the real settings. `-Platform cursor` adds it to Cursor's
`hooks.json` at `sessionStart` (once per conversation, since Cursor's per-prompt hook can
only allow or block), and `-Platform codex` to Codex's `hooks.json` at `UserPromptSubmit`;
Codex then waits for the person to trust the hook in its `/hooks` screen.

## What it is worth

| Result | Grade it supports |
|---|---|
| plan_check.py passes | the plan is complete in form (TESTED); not that it is right |
| A prior-art row you read at that version | Verified; from memory or a summary, Reported |
| A branch result | whatever the verification step grades it; this skill grades nothing |

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
