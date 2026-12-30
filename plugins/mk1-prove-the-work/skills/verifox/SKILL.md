---
name: verifox
description: >-
  Verifox proves work before you call it done. Use whenever asked to fix, build or change something, even a small fix, and before saying done, fixed or working: drive it as a user would, prove its test can fail, grade the evidence, say what was not tested. Also when repeating a helper's report or the user says Verifox. Not for a screenshot judged by eye.
metadata:
  version: "1.2.0.2"
  updated: "2026-12-29"
  enforcement: load-bearing (this file)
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
| TESTED | A test exercises it and was proven able to fail | your own red-then-green record: the test failing on the old code, then passing on the new |
| ASSERTED | Code read, looks right | never enough for code you changed |
| UNKNOWN | Not checked | the honest default |

For the code you changed, ASSERTED may never be reported as working.

## Steps

| # | Goal | Command or action | Check |
|---|---|---|---|
| 1 | Keep the old code to test against | before your first edit, copy each file you will change to a scratch folder (in a clean git project the last commit already holds it) | you can put the old code back |
| 2 | Find every copy of the behavior | search the project for the old logic, its callers, built or copied outputs (dist/, build/, caches) and dynamic lookups | every place that does the job is listed |
| 3 | Change the code, then the test that should catch the bug | edit; unskip or add the test | the test names the user-visible case |
| 4 | Prove the test can fail | put the old code back, run the new test and see it fail for the reason you expect; restore your change and see it pass | one red run, then one green run |
| 5 | Drive it the way a user reaches it | run the real command, page, build output or endpoint, not only the function | the observable read back |
| 6 | Check what it must not do | drive one wrong or edge input, and the old path users still run | nothing else changed |
| 7 | Check the neighbors | list the features that share the code you changed and drive each one | each one seen working, or named as not driven |
| 8 | Report | grade, artifact, and the bound: what you did not drive | a stranger can re-run it |

## Failures and fixes

| What happened | Fix |
|---|---|
| The new test passes on the old code too | The test misses the bug. Rewrite it to hit the exact input that broke, through the path the user takes, and run it again. |
| The new test still fails on your change | Your change does not fix the case. Read the failing assertion; fix the code, not the test. |
| You cannot get the old code back | Copy the folder, undo your edit there by hand, and run the test in that copy. |
| A test is skipped or marked flaky | Unskip it and run it; read the count including skipped. A skip over the failing case is the bug. |
| Tests pass but users run a copy (dist/, build/, an installed file) | Rebuild or redeploy, then drive the copy users run. |
| The same logic lives twice | Route both through one function; search again for the old pattern. |
| You cannot drive the user path here (no browser, server or device) | Grade TESTED or ASSERTED and name the gap in the bound. Do not call it working. |
| A helper or tool says done or tests pass | Read its diff, re-run its test and read the counts yourself, check no test was skipped or loosened, then report at the grade you verified. |

## Report shape

One line per claim: what, grade, artifact, bound. Example: "Discount clamps negatives:
TESTED (failed on the old code, 5 passed on the new); not driven: the checkout page." An unbounded
pass claim is the defect. *Done* is the operator stopping for now; *completed* is the
operator's word, never yours.

## Open on demand

- `reference/verification-protocol.md`: how to drive and read back each kind of
  surface (web page, setting, command line, API, scheduled job, data, sign-in).

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
