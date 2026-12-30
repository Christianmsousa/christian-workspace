---
description: Reproduces, isolates and fixes a bug in the right layer, with runtime evidence when reading is not enough, then verifies.
---

# Workflow: debug

Input: the symptom and, if known, the module or file (`$ARGUMENTS` if the tool provides it). Do not skip steps: each one depends on the previous. Never propose a fix before the cause is isolated.

## 1. Understand

Collect before opening files:

- The exact symptom: message, wrong value, missing data, loop, slowness. For a runtime error, the full stack trace; find the first frame in project code.
- When it happens: always, sometimes, only with certain data, only for some users or environments.
- What changed before it appeared: code, data, configuration, dependency.
- Expected behavior. Check the rule in code and tests; the "bug" may be a rule.

Write two lists: what is known and what is not.

## 2. Reproduce

Use an existing test, a request or a sequence of user actions, and keep the exact output. If it does not reproduce, stop, say what was tried and ask for what is missing.

## 3. Isolate

Trace the path layer by layer (screen, state, service, network, entry point, rule, persistence, data) and find where the value first becomes wrong. Read only what the current step needs.

| Family | Typical symptom |
|--------|-----------------|
| Stale value or closure | correct before, old value in the current action |
| Unstable dependency or cache key | refetch or recompute on every render, infinite loop |
| Missing dependency | effect or handler does not run |
| Race condition | data appears then vanishes, arrives out of order |
| Wrong cache invalidation | screen does not update after a write |
| Missing cleanup | duplicated behavior, memory growth |
| Unexpected data | null access, missing field, unknown enum value |
| Missing validation | bad input reaches the rule or the database |
| Wrong query or join | duplicated, missing or foreign-scope rows |
| Schema mismatch | works on a fresh database, fails on an old one |
| Permission | denied or allowed to the wrong user |
| Environment | works locally, fails in build or deploy |

For permission bugs, find the nearest flow that already does the same check and fix at the same layer.

State which hypotheses were ruled out and why.

## 4. Hypothesize

Write one sentence before changing anything:

> The bug happens because <cause>, which makes <effect>. The fix is <change>.

If you cannot fill it in, or there is more than one candidate, rank them:

```text
Hypothesis N: <one sentence>
  For: <what suggests it>
  Against: <what contradicts it>
  To check: <which value or log would confirm or refute it>
```

## 5. Gather runtime evidence

Required when reading the code cannot prove the cause: intermittent behavior, timing, real state or payload values. Do not fix by deduction.

1. Add the minimum instrumentation for the top hypothesis: values, call counts, reference changes, timestamps. Mark every line and temporary file with `DEBUG_TEMP`.
2. Prefer output you can read yourself (test output, server log, a local file) over asking the user to copy a console. Guard it so it never runs in production, and never log tokens or personal data.
3. Give exact reproduction steps: command, route, clicks, data.
4. Read the output and ask: which line proves this is the cause? If none does, instrument more precisely and repeat.

## 6. Assess

| Kind | Criteria | Action |
|------|----------|--------|
| Simple | one cause, one layer, no effect on other flows | fix directly |
| Complex | several layers, database change, contract change, or affects stored history | go through [`plan-feature`](plan-feature.md) and wait |

## 7. Fix

The smallest change that removes the cause, not the symptom. No refactoring along the way, one problem per fix. Do not hide the error with a catch-all, a silenced check or a default value. If the cause is bad data from another system, record what was observed before adding a guard. If more than three files must change, explain how they relate first.

## 8. Verify

1. Run the reproduction again.
2. Add or name the regression test that fails without the fix.
3. Type check, build or architecture check, and the tests of the affected area.
4. Check the neighboring behavior that shares the changed code.

## 9. Clean up

Remove all instrumentation and temporary files, then search for `DEBUG_TEMP`. Run the type check again.

## Static errors (types, lint, build)

Run the checkers first and group by file. Fix formatting with the project's formatter, then module resolution, then types. Never suppress with ignore comments or disabled rules. When a failure appears only in CI or deploy, compare the environment: file name case, clean cache, versions, variables.

## Report

```text
Cause: <one or two sentences>
Evidence: <line, log or test that proves it>
Layer and files: <list>
Fix: <what changed>
Test: <name, and whether it ran>
Not verified: <or nothing>
```
