---
name: verifox
description: >-
  Verifox proves work before you call it done. Use whenever asked to fix, build or change something, even a small fix, and before saying done, fixed or working: drive it as a user would, prove its test can fail, grade the evidence, say what was not tested, check the feature map. Also when repeating a helper's report or the user says Verifox. Not for a screenshot judged by eye.
metadata:
  version: "1.2.0.2"
  updated: "2026-12-29"
  optional_dependency: a judge client, not included in this pack, installed beside this folder as judge-client/scripts/judge.py (reference/judge.md) - for --judge and the decision at --record only; everything else runs without it, and those two say by name when it is missing
  enforcement: load-bearing (this file) + runtime-enforced (scripts/featuremap.py, scripts/prove_fail.py)
---

# Verifox: verify before done

Proves your work before you call it done.

You know what you meant to build, which is exactly what is under test, so reading
your own diff again is not verification. Fire this the moment you are about to
write *done*, *fixed*, *working*, *ready* or *should work now*.

## Grades: say which one you hold

| Grade | Means | Claim it only with |
|---|---|---|
| DRIVEN | Operated as a user operates it, outcome read back | the artifact: exit code, output line, status, rendered text, file |
| TESTED | A test exercises it and was proven able to fail | the `prove_fail.py` RESULT line, or your own red-then-green record |
| ASSERTED | Code read, looks right | never enough for code you changed |
| UNKNOWN | Not checked | the honest default |

For the code you changed, ASSERTED may never be reported as working.

## Steps

| # | Goal | Command or action | Check |
|---|---|---|---|
| 1 | Keep the old code to test against | from the project folder, `python <this folder>/scripts/prove_fail.py snapshot` before your first edit (it stays inside the project as .prove_fail_snapshot/ and step 4 removes it); in a git repo with uncommitted changes, skip this and use `check --git` | RESULT line says snapshot taken |
| 2 | Find every copy of the behavior | search the project for the old logic, its callers, built or copied outputs (dist/, build/, caches) and dynamic lookups | every place that does the job is listed |
| 3 | Change the code, then the test that should catch the bug | edit; unskip or add the test | the test names the user-visible case |
| 4 | Prove the test can fail | `python <this folder>/scripts/prove_fail.py check --test "<test command>"` | `RESULT: PROVEN` |
| 5 | Drive it the way a user reaches it | run the real command, page, build output or endpoint, not only the function | the observable read back |
| 6 | Check what it must not do | drive one wrong or edge input, and the old path users still run | nothing else changed |
| 7 | Where the project has a feature map, check it | `python <this folder>/scripts/featuremap.py --check --project <dir>` | exit 0, or each drift it names is fixed or stated |
| 8 | Report | grade, artifact, and the bound: what you did not drive | a stranger can re-run it |

## Failures and fixes

| What happened | Fix |
|---|---|
| `NOT PROVEN`: the test passes on the old code too | The test misses the bug. Rewrite it to hit the exact input that broke, through the path the user takes, and check again. |
| `FAILS NOW` | Your change does not fix the case. Read the failing assertion; fix the code, not the test. |
| `no snapshot` | Use `check --git` in a repo with uncommitted changes. With neither, copy the folder, undo your edit there by hand, and run the test in that copy. |
| A test is skipped or marked flaky | Unskip it and run it; read the count including skipped. A skip over the failing case is the bug. |
| Tests pass but users run a copy (dist/, build/, an installed file) | Rebuild or redeploy, then drive the copy users run. |
| The same logic lives twice | Route both through one function; search again for the old pattern. |
| You cannot drive the user path here (no browser, server or device) | Grade TESTED or ASSERTED and name the gap in the bound. Do not call it working. |
| A helper or tool says done or tests pass | Read its diff, re-run its test and read the counts yourself, check no test was skipped or loosened, then report at the grade you verified. |
| `featuremap.py --check` names drift or a stale proof | Re-drive that feature and `--record` it, or `--reaim` a moved range; never raise a ceiling to pass. |

## Report shape

One line per claim: what, grade, artifact, bound. Example: "Discount clamps negatives:
TESTED (PROVEN by prove_fail, 5 passed); not driven: the checkout page." An unbounded
pass claim is the defect. *Done* is the operator stopping for now; *completed* is the
operator's word, never yours.

## Open on demand

- `reference/full-guide.md`: the full guide. Read it for any workflow and
  the chain, the three bars (specified, intended, expected), both faces of a project
  (`--list`, `--compare`, `--live`), the optional judge step (`--judge`), production grade,
  what this skill never does, and the rules for changing it.
- `reference/feature-map-schema.md`, `reference/verification-protocol.md`,
  `reference/proof-capture.md`, `reference/pattern-conformance.md`,
  `reference/judge.md`: as the full guide's Files list says.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
