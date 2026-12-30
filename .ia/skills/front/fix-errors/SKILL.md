---
name: fix-errors
description: Fix type, lint, formatting and module-resolution errors in a front-end project with the smallest change and no suppressions. Use when the type check, linter or build fails.
---

# Fix front-end errors

No refactoring beyond what passes the check.

## Flow

1. **Collect** with the project's type check and lint; capture all output. Group by file and list everything before editing.
2. **Order**: formatting (run the formatter, never by hand), then module or generated-cache errors (may be false positives), then type errors, then lint logic errors.
3. **Fix** per file: read it first, smallest change.

| Error | Approach |
|---|---|
| Type mismatch | correct the type at the smallest surface; do not widen to `any` |
| Missing property | add to the type if the contract has it, otherwise fix the access |
| Module not found | check exact file casing, then path alias, then stale generated types |
| Unused variable | remove it or use it |
| Hook rule | restructure; never disable |
| Generic or inference | adjust the signature; a minimal cast only with a reason |

4. **Verify** by running the same commands again. A build is needed for resolution errors that only appear in CI; do not run it over a dev server's output.

## Rules

- No `@ts-ignore`, `@ts-expect-error` or lint disables.
- A fix touching more than two files: explain the impact first.
- Pre-existing errors: fix if in scope, otherwise list them.
- Ambiguous intent: ask.

## Report

```text
Fixed:   <file: kind>
Pending: <file:line: error, why it needs a decision>
```
