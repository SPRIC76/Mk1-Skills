---
name: fitcheck
description: "Fitcheck audits harness efficiency: measures the instruction text that loads every turn, keeps there only what every turn needs and points at the rest. Use for Fitcheck, a harness efficiency audit, context load, always-on rules, or what global or project instructions load each turn. Not for rewriting text denser, product code, deleting a rule that did not fire, or a public release."
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.9+ and nothing else
---

# Fitcheck

Keeps every turn's instructions lean.

Global and project instructions hold only what must be true on every turn. Important material that is not needed on every turn stays on disk, and the always-on file points at it. The full text is not deleted.

## Measure first

Run `scripts/measure.py` on the instruction folders and on any `CLAUDE.md` or `AGENTS.md` in the workspace. It prints an on/off token estimate and flags an always-on file over 1,500 tokens, and files whose text is identical. It does not edit anything.

Do not cut before that table exists. Do not raise the 1,500 line to fit a file you want to keep always-on. A file that earns its place stays, and the table says why.

## What stays on every turn

Agent identity, the safety line that would be violated if it were only remembered, and the orders that apply before any extra read. Verbatim rule statements stay verbatim. A pointer replaces an essay, a diagram, a history header, and a second copy of the same opener.

## What moves, and where

| Finding | Move |
|---|---|
| An always-on essay whose living body already exists | Leave a short card. Point at the living body. |
| A generated opener pasted in full on every turn | Keep a short always-on card. Write the full text to a sibling with `alwaysApply: false`. If a writer would paste the full text back, change that writer in the same pass. |
| The same file loaded twice because of its name (`CLAUDE.md` beside the agent's own opener, or `CLAUDE.md` identical to `AGENTS.md`) | Keep the file on disk for the tool that owns that name. Stop the second injection when the product has a switch. If the switch also drops a contract the checker still enforces, say so, and confirm on the next session. |
| A rule that did not fire this session | Leave it. Unused is not unused forever. |

**Text that stays but is too long.** When what is left in the always-on layer still runs over the line and every sentence is needed, do not shorten it here. Hand it to a lossless densify step, one that rewrites it denser and fails if any sentence of yours is left uncarried. Then measure again.

One change, then measure again. Where your setup checks rule changes, run that check.

## Do not

- Delete a rule, a contract, or a generated opener.
- Hand-edit a generated file unless the writer is changed so the next write keeps the short card.
- Edit `hooks.json`.
- Weaken a checker so the new shape passes.
- Treat this session's already-loaded prompt as proof. The next session is the check.

## On Cursor

Always-on files are `~/.cursor/rules/*.mdc` with `alwaysApply: true`. A file with `alwaysApply: false` and a description is requestable: the listing shows the description, and the body is read when the task is that work. `CLAUDE.md` and `AGENTS.md` in a workspace are injected by filename. The Claude import switch is `cursor/importClaudeCodeAgents` in Cursor's state store. Off means the next chat might drop `CLAUDE.md`. If the next chat still recites another agent's opener, the product is injecting by filename.

## On Claude Code

The session-start file is `CLAUDE.md` at the repo root, plus the user-level file. Do not replace it with the Cursor card. Measure it, and move history and essays into a file Claude reads on demand, leaving the every-turn orders in `CLAUDE.md`. A pointer is not a second copy of the essay.

## On OpenClaw

Do not overwrite `AGENTS.md`. Measure the session-start file OpenClaw already loads, and keep its own rules ahead of this skill.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
