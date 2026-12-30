---
description: Create, change or review an interface with proportional investigation, an explicit brief, preserved behavior and validation on the rendered screen.
---

# Workflow: design-ui

Input: a screen, component or flow and the visual outcome wanted. It does not authorize functional changes: behavior, permissions, state, API calls, validation and business rules stay unless the request includes them.

## Size it first

| Level | Example | Path |
|---|---|---|
| 1 Local adjustment | color, spacing, copy, existing variant | inspect component and token, one line of invariants, change, render the region, quick check of hierarchy, alignment, overflow, focus, behavior |
| 2 Component or screen | reorganize a form, add a state, new screen | all steps |
| 3 New or broad flow | several screens or patterns | [`plan-feature`](../shared/plan-feature.md) first, then return here |

State the level. A level 1 that turns out structural moves up; say why.

## Steps

1. **Investigate**: implementation, parent, states, functional owners, one analogous screen, tokens. Capture "before" if it renders. Resolve facts in the code before asking.
2. **Brief**: the fields in [`design`](../../references/front/design.md#brief). Name the source of each requirement, label assumptions and fixtures, write observable acceptance criteria and the routes, states and viewports to test.
3. **Direction**: run [`design-plan`](../../skills/front/design-plan/SKILL.md) with the [`ui-designer`](../../agents/front/ui-designer.md). For level 3 compare three alternatives with different named layout models and state the trade-off.
4. **Structure**: regions, reading order, grouping, composition. Reuse before extending; logic stays in its owner.
5. **Refine**: tokens, spacing, density, action emphasis, all applicable states, narrow and intermediate layouts, motion only if it explains change.
6. **Technical checks**: narrowest tests, type check, lint.
7. **Render** at the sizes that matter: 390x844, 768x1024, 1440x900; 1920x1080 for dense or full-width screens. Realistic long values. Reuse a running server. If it cannot render, say exactly what blocks it.
8. **Critique**:
   - run the [render inspection](../../references/front/design.md#render-inspection) and open every capture;
   - measure finish with the [craft searches](../../references/front/craft.md#code-searches);
   - run [`design-review`](../../skills/front/design-review/SKILL.md);
   - level 2 and 3 with interaction: [`accessibility-reviewer`](../../agents/front/accessibility-reviewer.md).
9. **Correct** in-scope failures, render again what they affect, keep finding and recheck together. A defect that persists without progress or needs out-of-scope change is reported as unresolved.
10. **Deliver**: outcome and why it serves the task; invariants kept; checks run; viewports and states inspected with evidence; findings and rechecks; failed or blocked items.

## Verdicts

Use [`design`](../../references/front/design.md#verdicts). Declare visual validation only when every applicable criterion passes on the final version. Screenshots are temporary; do not commit them.

## Stop and ask

A missing product choice changes hierarchy or flow; the result needs a contract change; the only way is a parallel design system; fixing a design-system gap would expand beyond the task.
