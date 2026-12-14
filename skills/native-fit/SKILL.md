---
name: native-fit
description: >-
  Native fit asks whether the platform already does the job before a custom
  piece is built. Use before adding a cron, hook, dispatcher, memory layer, or
  skill. A scaffold names the native feature, a watch, and a review date. Not
  for measuring the always-on token load.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.9+ and nothing else
---

# Native fit

Keeps your setup on top of the platform, never rebuilding it.

Models and platforms improve faster than custom setups. A workflow built to
cover last year's gap keeps running after the platform closes it, and then it
costs attention, tokens and failure surface while a plain setup gets the
better native feature for free. This skill keeps every custom part honest
about which side of that line it is on.

## The two questions

For each working part, ask:

1. As models get stronger, does it **gain** value, **hold**, or **go to zero**?
2. Does it **feed** a native surface, or **stand in** for one?

| Role | Ages | Meaning |
|---|---|---|
| intent | gains | What only the operator holds: goals, taste, standing orders, the backlog. |
| verifier | gains | A check, eval or second pass. A stronger model is still checked. |
| bridge | holds | Carries work across platforms, vendors or sessions that no single platform spans. |
| native | holds | The platform's own feature, used as it ships. Name it; never rebuild it. |
| ops | holds | Upkeep of the runtime itself: disk, database, health, commits. |
| view | holds | A human-facing view. A stronger model does not replace the operator seeing the system. |
| scaffold | to zero | Compensates for a model or platform gap. It must carry an expiry. |

| Verdict | Means |
|---|---|
| keep | Durable. Keep as is. |
| keep-thin | Keep only the part the native feature lacks; retire the rest after a side-by-side run. |
| re-home | Keep the check; move its trigger onto a native surface (hooks, scheduled tasks) instead of a private scheduler. |
| sunset-candidate | A native feature covers it; retire after a side-by-side run. |
| already-off | Retired or disabled; nothing left to run. The checker sets it from a member's lifecycle. |

## Workflow

1. **Inventory.** List every working part by a stable id (`cron.x`, `hook.y`,
   `skill.z`). Put the full list in the ledger's `inventory`, so a new part
   that nobody classified fails the check.
2. **Register native features with evidence.** One entry per capability the
   platform ships. `Verified` only when the feature is present or exercised in
   the session writing the entry; otherwise `Reported`, with the source.
   Read the platform's current documentation or release notes first: the
   point is today's platform, not the one the setup was built for.
3. **Classify.** Group parts into families that share a role and verdict.
   Judge from each part's description; mark a part judged on its name alone.
   A scaffold names its native counterpart, what to watch, and a review date.
4. **Check.** `python scripts/native_fit.py check <ledger.json>`. Set
   `scaffold_ceiling` to the live scaffold count on the first run; from then
   on it only comes down. `watch` is the cheap pass: `QUIET`, or `MATERIAL`
   when a part was added or removed, the platform version changed, the
   always-on token total moved by the ledger's bar, or a review date passed.
   `MATERIAL` copies the ledger into the rollback folder and appends one line
   to `native-fit-swings.md`.
5. **Gate every new mechanism before it is built.**
   `python scripts/native_fit.py gate --role <role> --native-covers yes|partly|no [--natives a,b --watch "..." --review-by YYYY-MM-DD --ledger <ledger.json>]`
   - `USE-NATIVE`: the platform does it. Build nothing.
   - `BUILD`: a durable role, or a scaffold that will expire. A scaffold is
     recorded in the ledger and the ceiling raised in the same change.
   - `HOLD`: a scaffold with no replacement named, no watch, or no future
     review date. Name them, or do not build it.
6. **Retire.** Run the scaffold and the native feature side by side on real
   work. When the native one does as well, retire the scaffold, record it,
   and lower the ceiling; the check fails until you do.
7. **Re-measure** at each platform or model release and at every review
   date. The check fails on a passed date, so a scaffold cannot outlive its
   reason silently.

`python scripts/native_fit.py report <ledger.json>` prints a markdown summary
for a person: counts by role and verdict, each scaffold with its review date,
and anything due.

## In the chain

This skill is the gate in a longer procedure, and each neighbor is optional:
it runs alone, and a step whose neighbor is not installed is done by hand.

- **Comes after:** a workflow-capture step, when a repeated step has qualified
  to become a tool; and a verification tool, when verified work added or
  retired a scaffold and the ledger must record it.
- **Hands off to:** a skill-packaging standard, on `BUILD` when the piece is a
  skill; a tests-that-can-fail discipline, on `BUILD` of a script or check,
  and on every retirement, so the checks the scaffold carried are named
  against this ledger entry rather than read as a lowered test floor.
- **Returns:** to a workflow-capture step on `USE-NATIVE` (its "better than
  remembering it" answer is no: the platform already does it) and on `HOLD`
  (name the replacement, the watch and the review date, or record why not).

## The ledger

A JSON file; `assets/ledger-template.json` is a complete small example.

| Key | Holds |
|---|---|
| `inventory` | Every part id. Optional, but without it coverage is unbounded. |
| `native` | `id: {capability, platform, evidence, status}`; status `Verified` or `Reported`. |
| `families` | `{id, role, verdict, natives, watch, review_by, why, members}`; each member `{id, lifecycle}`. |
| `self` | The audit's own outputs, `{path, role, verdict, natives, watch, review_by, why}`. Classify them too: a digest the platform's memory could replace is a scaffold. |
| `scaffold_ceiling` | The ratchet. Live scaffolds must equal it. |
| `review_by` | The ledger's own next re-measure date. |
| `factor` | On each family: `file`, `native`, `moved`, `efficacy`, `efficiency`. |
| `floor` | `readback`, `completion`, `self-check`, `harness`, each with a wired path. A loss names `successor`. |
| `discover` | `{id, root, path}`. `tokens: true` counts toward the always-on total. |
| `watch` | `bar` (1500 unless set), `platform`, `tokens`, `fingerprints`, `scan`. |

A ledger can be written by hand or generated by a build; when generated, keep
the build free of the current date so it stays reproducible, and let `check`
read the date.

## Anti-patterns

- **A pin with no re-measure date.** Pinning a model or tool version stops
  drift, and also locks out the next improvement. Give every pin a review date.
- **A second scheduler.** Running checks from a private cron layer when the
  platform has hooks and scheduled tasks. Re-home the trigger; keep the check.
- **Rebuilding the agent loop.** The platform's tool loop, agent loop and
  subagents are native. A custom system adds the contract (goal, verifier,
  state, stop), not another loop.
- **Calibration from memory.** Judging what the platform can do from training
  data or last quarter's notes. Look at the live platform and mark evidence.
- **Group claims.** Saying a family runs because one member does. Check each
  member's own state.
- **Exempting the audit.** The ledger's own digests and views are classified
  like everything else.

## Bound

The checker holds a ledger to its own rules: coverage, expiry, the ratchet and
dates. It does not decide whether a role is right; that judgment stays with
whoever writes the ledger, and a part judged on its name alone should say so.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
