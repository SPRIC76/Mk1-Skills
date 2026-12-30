---
name: ripplemap
description: "Ripplemap traces what depends on what in a repository: what uses what, how A reaches B, what a change breaks and which tests to run, load-bearing files, import cycles and a reading order. Use for what depends on what, change impact, tests a change needs, or where to start reading a codebase. Not for how code works, exact strings, diagrams or proving a feature works."
metadata:
  version: "1.0.1.0"
  updated: "2026-12-30"
  works-with: any agent that reads SKILL.md and can search files
---

# Ripplemap — what depends on what

Shows what a change can break before you make it.

Before changing shared code, trace what the change can reach and which tests to run, then
run those. The trace finds them; it does not verify them.

## Trace a change

1. **Name the targets:** the files and symbols you are about to change.
2. **Find direct users.** Search the whole project for imports of each file, calls of each
   symbol, subclasses, links and page references, and places that name the file in a
   string or build its path from parts (how a test reads a source file).
3. **Follow each user outward** the same way, one depth at a time, until nothing new turns
   up. Keep a visited list so a cycle does not loop.
4. **Name the tests** among them, and any test you changed.
5. **Report** each dependent by depth and via whom, then `tests to run:`.

## Honest edges

| Mark | Means |
|---|---|
| seen | an import, base class or call through an imported name, with its file and line |
| by name | only a matching name connects them; say so |
| ambiguous | two local files could satisfy it; report both, never guess |
| unresolved | could not be followed (built at run time, reflection, a plugin lookup); report it |

Skip dependency and build folders. A file you never opened is not a file nothing depends on.

## Other questions

| Question | How to answer |
|---|---|
| How does A reach B? | the shortest chain, each hop with its kind and line |
| What is load-bearing? | the files with the most direct users |
| Are there import cycles? | each cycle with the line that closes it |
| Where do I start reading? | README, the runnable entry, what it reaches, then tests |

An edge is not proof a feature works; that still takes driving it and reading the result.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
