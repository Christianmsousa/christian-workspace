---
description: Audit a class of visual, component or accessibility defect across several screens - measure, show, let the user decide, fix and measure again.
---

# Workflow: audit

Use when a defect class is suspected on more than one screen, a new rule is adopted, or before declaring a flow visually validated. A single local defect is just fixed. The order matters: fixing while discovering produces rework, and the same defect returns on the next screen.

## Steps

1. **Name the rule.** If no reference states it, write it first: threshold or formula, how to check it (code search, render measurement, review only), where it stops applying, its class ([`design`](../../references/front/design.md#evidence)). Adding it to a reference needs the user's agreement. Measuring is always allowed; changing is not until step 5.
2. **Scope.** Name the screens or files. Never "everything" by default. State what is skipped.
3. **Measure.** Use the [craft searches](../../references/front/craft.md#code-searches) and the render. Open each hit and drop false positives; unchecked counts are marked "raw". For accessibility run [`accessibility-reviewer`](../../agents/front/accessibility-reviewer.md); independent measurements may run in parallel. Change nothing.
4. **Show** one table:

| Rule | Kind (mandatory, norm, reported) | Count | Reach (local, shared component with its users, shared code) | Conflicts with a product decision |
|---|---|---|---|---|

   Then propose what to fix now, what to leave open and what to drop. Call out changes to shared components by name.
5. **Decide.** Wait for the user. Approval covers only the rows named.
6. **Fix** shared sources before their users, tokens before values.
7. **Measure again**, same scope and method. Report before and after counts, not "fixed". One screenshot per changed screen to confirm nothing else moved.

## Stop

- The scope is protected: measure and report, do not fix.
- A measurement fails: say which rule was not measured; do not replace it with an impression.
- A rule contradicts a recorded product decision: the decision wins until the user changes it; record the conflict.
