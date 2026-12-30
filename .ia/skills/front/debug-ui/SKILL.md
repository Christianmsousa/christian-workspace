---
name: debug-ui
description: Investigate a front-end bug by reproducing, isolating and proving the cause before changing code, with temporary runtime instrumentation when reading is not enough. Use for UI bugs, loops, stale data, console errors and intermittent behavior. For type and lint errors use fix-errors.
---

# Front debug

Never fix before the cause is isolated. Never hide an error with a generic `try/catch`.

## 1. Understand

Write what is known and unknown: exact symptom, full stack trace (first frame in project code), steps, data that triggers it, always or sometimes, what changed recently.

## 2. Hypotheses

Rank them. For each: evidence for, evidence against, and the observation that would confirm or kill it.

| Symptom | Likely causes |
|---|---|
| Old value persists | stale closure, state copied from props |
| Refetches forever or every render | unstable key or dependency |
| Maximum update depth | effect setting state that changes its own dependency; new object or array each render |
| Effect fires too little or too much | missing or unstable dependency |
| Data appears then vanishes, wrong order | race between requests or with invalidation |
| Screen stale after save | missing or wrong invalidation |
| `undefined is not iterable` | payload differs from the type, mapping missing |
| Duplicate behavior, growing memory | no cleanup of listener, timer, subscription |
| Deep link does not open | consumed while data was still loading |
| Overlay keeps old data | not reset on close |
| Works locally, fails in CI | file casing, environment variable, build-only rendering |
| Hydration mismatch | time, random or browser-only value during server render |

## 3. Read the code

Follow the path: component, screen logic, data hook, service, endpoint. Read only what the current hypothesis needs. If the cause is provable from code, skip to 5.

## 4. Instrument (runtime bugs)

Use when real values or order are needed: races, stale closures, intermittent, unexpected API data. Never correct by deduction in that case.

- Log only what tests the top hypothesis: inputs, dependency values, render count, whether a reference changed, request and response order.
- Prefix every line and temporary file with `DEBUG_TEMP`. Development only. Do not log secrets or personal data.

```ts
const previous = useRef(items)
console.log('[DEBUG_TEMP] items', { changed: previous.current !== items, length: items.length })
previous.current = items
```

- If you cannot read the browser console, send logs to a temporary development-only endpoint that appends to an ignored file, and delete it afterwards.
- Reproduce: give exact route, clicks and data; reuse a running server; browser tools first, the user only when needed.
- Check each hypothesis against the output. Ask: which line proves this is the cause? If none, instrument again more narrowly.

## 5. State the cause

"The bug happens because [cause], which makes [effect]. The fix is [smallest change]." If you cannot write it, return to 2.

## 6. Fix

Smallest change to the cause. No surrounding refactor, one problem at a time. More than three files: explain how they relate first. Unexpected API data: document it before adding a guard.

## 7. Verify and clean

- Same reproduction no longer fails; adjacent behavior intact.
- Type check and tests of touched files. Add a regression test or say why not.
- Remove all instrumentation; search for `DEBUG_TEMP` to confirm.

## Report

Symptom, proven cause and its evidence, change, how verified, what was not verified.
