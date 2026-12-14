---
name: unhamperharness
description: >-
  Runs a whole audit of an agent setup in one pass: instructions, the harness
  that runs agents, load, spend, skills, tests, claims, exposure, routing and
  hard limits. Use when the user says Unhamperharness, or asks for a platform
  audit, a full audit, a harness audit of everything, or a health check of the
  whole agent system. Not for one aspect alone; use that aspect's own skill.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; scripts need python 3.9+ and nothing else
  optional_dependency: each stage's own skill, installed beside this folder (promptaudit, fitcheck, costcatch, skillshaper, testcatch, verifox, leakcatch, native-fit, routecraft). A stage whose skill is absent is reported NOT RUN and the rest still run.
---

# Unhamperharness

Audits your whole agent setup in one pass.

One pass over a whole agent setup, so nothing is audited twice and nothing is skipped without saying so.

A setup is audited in parts by different tools: one reads the instruction text, one measures load, one checks the tests. Run alone, each leaves the others' ground uncovered, and nobody can say what the whole looks like. This skill is the order of work and the one report. It does no auditing of its own: every stage belongs to the skill that already covers it.

## Stages

| Stage | What it covers | Covered by | How |
|---|---|---|---|
| instructions | Instruction text that went stale | promptaudit | script |
| harness | Limits the agent cannot see, no clock, no way to report a broken environment | promptaudit | script |
| hooks | Hooks that run on every turn; the default model the settings file sets | promptaudit | script |
| structure | Stacked checks, forced steps, required delegation, fixed roles, one rule set for unlike models | promptaudit, its harness page | by hand |
| conflicts | Lines that disagree, above all after an edit | promptaudit, its harness page | by hand |
| load | How much text loads before the first word | fitcheck | script |
| spend | Where the spend went, and the one lever to test | costcatch | script |
| skills | Every skill valid, loadable, with a trigger that reaches the listing | skillshaper | script, once per skill |
| tests | Tests and guards weakened or removed | testcatch | script |
| claims | What is said to work, against proof | verifox | script |
| exposure | Secrets and private details the public can see | leakcatch | script |
| native | Custom pieces the platform now does itself | native-fit | by hand |
| routing | Which model and effort each kind of work gets | routecraft | by hand |
| connections | Connectors, plugins and tools loaded and never used | promptaudit, its patterns page | by hand |
| walls | Hard limits enforced in code, or only written down | promptaudit, its patterns page | by hand |
| continuity | Each agent reads the others' work itself; the user never carries it between them | promptaudit, its harness page | by hand |
| copies | Copies of one master that drifted apart | promptaudit, its drift check | by hand |

The list is data: `scripts/stages.json`. Add a row to cover a new aspect; point a row at another skill to change who covers it.

## Steps

1. **Scope.** Name the project folder and the model or models the setup serves. A setup that serves models of different strength is audited once per tier, because structure that slows the strongest can be what holds up the weakest.
2. **Run the scripted stages.** `python scripts/audit.py <project>` (add `--out report.md` to keep the table). It runs each stage's own read-only script, stops a stage at its time limit (`--stage-seconds`, default 300), and ends in one `RESULT:` line. `--only <stage>` runs one.
3. **Read each state.** `OK`: that script found nothing. `FLAGGED`: open that stage's skill and follow it on what was found; a flag is a place to look, not a verdict. `NOT RUN`: the covering skill is not installed, or the project lacks what the stage needs; the aspect is uncovered, so say so in the report. `BY HAND`: no script can judge it; work through the page named. `STOPPED` or `CRASHED`: rerun that stage alone with a longer limit, and report it if it repeats.
4. **Do the by-hand stages.** Each one names the page to work from. Do not skip one because the scripted stages came back clean.
5. **Triage across stages.** One list, highest impact first. For each finding: the stage, the exact text or code with `file:line`, what it costs (money, time, accuracy, or what the agent cannot do because of it), and one action: remove, relax, replace with something lighter, or keep with the reason. The same cause often shows in several stages (a long always-loaded file is a load finding, a spend finding and an instruction finding); report it once, under its cause.
6. **Keep what is not a patch.** Required approvals, hard limits on credentials, spend, destructive steps and public release, rules that protect meaning or privacy, checks that live in code, and the user's stated preferences stay, whatever a stage flagged. Where a finding is the user's own rule, quote it and bring the change as a choice.
7. **Report.** A short summary of overall health and the biggest wins; the stage table with each state; the triaged findings; the fix list in order; what was not covered and why; what needs the user's judgment. Change nothing unless the request said to.
8. **Measure.** Before and after each change, run the user's own cases and compare score and cost, one change at a time. Rerun this audit after a model release or a large change to the setup; the stage counts should only fall.

## When it fails

| What happened | Fix |
|---|---|
| `python scripts/audit.py <project>` shows a stage `NOT RUN` | Install that stage's skill beside this folder, or pass `--skills-home <folder>`; until then report the aspect as uncovered. |
| A stage shows `STOPPED` | Rerun it alone: `python scripts/audit.py <project> --only <stage> --stage-seconds 900`. |
| A stage shows `CRASHED` | Run that skill's own script directly to read the error; the fault is in that skill or its input, not in the audit. |
| A stage shows `FLAGGED` on a clean project | Read that skill's ledger or baseline option; an accepted finding is recorded there, not ignored here. |
| An agent in the audit says it cannot see another agent's or session's work | Not a finding yet. Search the full tool list, unloaded tools included, for a session, transcript or message tool and try it; ask the user only with the list of routes tried. |
| `RESULT: FAIL no stage named ...` | Use an id from the Stages table. |

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
