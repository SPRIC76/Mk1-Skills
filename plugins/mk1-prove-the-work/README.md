# Prove the work

Proof before "done."

Six skills, each a set of instructions your coding assistant follows when a job calls for it.

| Skill | What it does |
|-------|--------------|
| Verifox | Proves your work before you call it done. |
| Failfirst | Writes tests that actually go red when it breaks. |
| Statewise | Draws a flow, then proves it can't break. |
| Browsetest | Measures the page instead of trusting the screenshot. |
| Ripplemap | Shows what a change can break before you make it. |
| Leakproof | Finds what your public face shouldn't show. |

## Try it

Add the plugin, open a project, then ask your assistant:

- "I changed the checkout total. Prove it works before you say it's done."
- "This test passes. Would it catch the bug it's meant to catch?"
- "Is there anything in this project that shouldn't be public?"

## What runs on your computer

The skills are plain written instructions and a few Python scripts (Python 3.10 or newer, and git for some). A script runs only when your agent uses its skill. Nothing is sent to MK1. Leakproof opens a web address only when you give it one to check. Statewise's deeper check needs Java and the free TLA+ tools, which you download yourself.

## License

Freeware: see LICENSE. Please link to [mk1made.us](https://mk1made.us) rather than rehosting.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
