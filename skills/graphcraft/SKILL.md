---
name: graphcraft
description: "Graphcraft builds a deterministic dependency graph of a repository: what uses what, how A reaches B, what a change breaks and which tests to run, load-bearing files, import cycles, a reading tour and an HTML view. Use for what depends on what, change impact, tests a change needs, or where to start reading a codebase. Not for how code works, exact strings, diagrams or proving a feature works."
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.10+, git optional
---

# Graphcraft — what depends on what

Shows what a change can break before you make it.

The feature map says what a project can do. The graph says what its files do to
each other: before changing shared code, ask it what the change can break and which
tests to run, then drive those — the graph finds them, it does not verify them.

| Question | Command (`scripts/graphcraft.py … --project <dir>`) | What it reads back |
|---|---|---|
| What does this file use, and who uses it? | `explain <file\|symbol>` | imports out, importers in (tests marked), externals with stdlib told apart, what did not resolve |
| How does A reach B? | `path <a> <b>` | the shortest chain, each hop with its kind and line; the reverse chain when only that exists |
| What can this change break, and what do I run? | `affected <file…>` or `affected --since <ref>` | every dependent by depth and via whom, then `tests to run:` (changed tests too); deleted and untracked files named |
| What is load-bearing? | `hubs [--top N]` | in / out / how many dependents are tests |
| Are there import cycles? | `cycles [--links] [--fail-on-cycles]` | each cycle with the edge and line that closes it; exit 1 with `--fail-on-cycles` |
| What are the subsystems? | `clusters` | Louvain communities in a fixed order, and the files with no edge named on one line |
| Where do I start reading? | `tour [--steps N]` | README, the runnable entry, what it reaches, then tests |
| Can I see it? | `html --out <file>` | one self-contained page — no CDN, no fetch, phone width, dark mode |
| Can another tool use it? | `json [--out <file>]`, then `--graph <file>` on any command | the whole graph, sorted, byte-identical run to run |

It reads Python by `ast`; JS, TS, JSX, TSX, MJS, Astro, Vue and Svelte by a
tokenizer that skips strings and comments; Markdown links and wikilinks; and HTML
script, link and src references, Flask `url_for` included. A file named in a string
literal, or a path joined from parts (`os.path.join`, `Path / "x"`), is a
`references` edge — that is how a test that reads a module's source text is found.
It walks `git ls-files` inside a repo and skips node_modules, dist and .git.

**Honest edges.** An edge read from an import, a base class or a call through an
imported name is EXTRACTED. An import only sys.path could satisfy, matched to the
one local file of that name, is marked `[by name]`. A bare call whose name is
defined in exactly one other file is INFERRED and counts only with `--inferred`.
An import two local files could satisfy is reported ambiguous, never guessed. What
did not resolve is reported by file and line, not dropped.

**It never** writes into the project, asks a model, fetches anything, follows a
symlink, or takes a git lock (`GIT_OPTIONAL_LOCKS=0`); and it refuses a file it
never saw (exit 2) rather than saying nothing depends on it. Every command ends in
a `RESULT:` line — exit 0 ok, 1 a finding, 2 could not run.

**Beside its siblings.** How or why code works is a code-search tool's; an exact string
or file name is grep's; a diagram of an architecture is a diagramming skill's. The graph is
structure only, and a graph edge is not proof a feature works — that is still the
drive-and-read-back loop of a verify-before-done skill.

## Files

- `scripts/graphcraft.py` — the dependency graph: `explain`, `path`, `affected [--since]`, `hubs`, `cycles [--links] [--fail-on-cycles]`, `clusters`, `tour`, `html`, `json`; `--graph` answers from a saved export, `--inferred` adds name-matched calls

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
