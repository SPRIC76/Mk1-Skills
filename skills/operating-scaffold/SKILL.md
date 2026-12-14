---
name: operating-scaffold
description: "Operating scaffold keeps a workflow instruction in its original form and its layered reading, and builds a modular invocable (skill, script or check) in the same pass when a repeating step can be one. Use when the user hands a verbatim prompt, attachment or data to integrate or calibrate a workflow, when a resource row is added, or when a repeating manual step could become a tool for the operating scaffolding. Not for ingesting a knowledge inbox, answering from a wiki, auditing harness cost, or proving a code change works."
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.9+ and nothing else
---

# Operating scaffold

Keeps your words whole and turns repeats into tools.

A step that still depends on someone remembering it is not yet part of the
workflow. This skill is how that step becomes a thing the next session runs.

## When it runs

- You hand over a verbatim prompt, an attachment, or data for integrating or
  calibrating a workflow.
- A row is about to be added to your resource log.
- A step repeats, or is about to, and a person still has to remember it.

## What one pass does

1. Keep the original words whole. The log row points at the verbatim entry.
   It does not shorten them.
2. Write the layered reading beside that original: what it was aiming at,
   which earlier rule it extends, and what it does not replace.
3. Run the checker. Both calls are local. Neither writes a file.

```text
python scripts/retain.py row --original "<where the original words are>" --layered "<where the reading is>"
python scripts/retain.py qualify --repeating yes --portable yes --beats yes --free yes --scaffolding yes
```

`row` exits 1 unless both fields have text. `qualify` prints `RESULT: BUILD`
only when every flag is yes. Any no prints `RESULT: HOLD` and names the flag.
A missing flag exits 1. The five flags:

| Flag | Yes means |
|---|---|
| repeating | The step repeats, or it is the kind of step that will. |
| portable | Another session can run it as a skill, a script, or a check. |
| beats | It is better on effectiveness, consistency, efficiency, or reliability than remembering it, and the platform does not already do it. Check what the platform already does first; if it does this, the answer is no. |
| free | It costs nothing beyond what this machine already runs. |
| scaffolding | Its purpose is the workflow itself. |

4. On `BUILD`, make the invocable in the same pass: a skill in your skills
   folder, with a description that says when to use it and what it is not
   for, and a script whose first run can fail. On `HOLD`, record which flag
   said no on the resource row and do not build.
5. The minimal human loop is the result of that calibration. It is not a
   reason to skip the build.

## What this skill does not do

It does not ingest an inbox, answer from a wiki, price a harness, or prove a
code change. Those are other jobs.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
