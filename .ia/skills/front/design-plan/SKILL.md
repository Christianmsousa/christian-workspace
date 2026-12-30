---
name: design-plan
description: Decide a screen's layout model, component families, action hierarchy, form grouping and states before drawing or coding it. Use before creating or restructuring a screen, panel, drawer, modal or form. Not for a local color, spacing or copy change, and not for reviewing something built (use design-review).
---

# Front design plan

Decide composition before content is placed. This skill decides; it does not draw or implement.

## Level

| Level | Runs |
|---|---|
| 1 Local adjustment | does not run |
| 2 Component or screen | affected slots only |
| 3 New or broad flow | all slots plus alternatives |

State the level. A level 1 with structural consequences rises to 2.

## Method

1. **Resolve the task**: what is the person doing, when, to finish what?
2. **Read the contract** for every value shown or collected. A field the contract lacks does not exist.
3. Read the current screen and one analogous one.
4. **Choose the layout model by name** with the ladder in [`composition`](../../../references/front/composition.md#choosing). A tie means two dominant tasks: split or drop one.
5. **Size the constraints**: real container widths, height budget, row and control heights, touch target floor, from the code. Never from a neighbouring screenshot.
6. **Choose component families** ([`components`](../../../references/front/components.md#choose-the-family-by-the-task)) and check what exists.
7. **Decide states** ([`state-management`](../../../references/front/state-management.md)).
8. Level 3: three alternatives with different named models; same task and content; trade-off; choice.

Load [`design`](../../../references/front/design.md) and at most one or two other references.

## Output

```markdown
## Plan: <screen or flow>

Level: <1 | 2 | 3, why>
Task: <who, when, finishing what>
Contract: <file or endpoint for each value shown or collected>

### Structure
Layout model: <name; runner-up and why not>
| Region | Size | Dominant task | Does not do |
|---|---|---|---|
Constraints: <widths, height budget, row and control heights, target floor>

### Components
Hierarchy: <first, second, third>
Actions: <primary per decision; secondary; destructive and how separated>
Fields: <family per field and the set size that decides it; existing component; gaps>
Search and filters: <approach or none>
Form grouping: <order, columns, what is disclosed; none of it required>
Keyboard and focus: <per overlay, menu, form>

### States
| State | Applies | Treatment |
|---|---|---|
| initial loading, refresh, first-use empty, no results, recoverable error, blocking error, permission, disabled, partial, success, zero as data |

### Behavior
Narrow and wide: <what stays, wraps, moves>
Invariants: <what must not change>
Evidence: <routes, states, viewports that prove it>

### Open questions
<only what blocks, or none>
```

Level 3 adds:

```markdown
| # | Layout model | Reading path | Actions | Narrow behavior |
|---|---|---|---|---|
Trade-off: <one sentence>
Chosen: <which and why, in terms of task and content>
```

## Signs of a bad plan

"Two columns" (not a model); "comfortable spacing" (not a measurement); "a dropdown" (which family, how many options); blank state rows; a reason based on the golden ratio; a value with no contract. A plan past about a page means too many dominant tasks.

## Stop and ask

A product choice changes the model or flow, the contract cannot support the screen, or only a parallel design system would express it. Then hand off to [`design-ui`](../../../workflows/front/design-ui.md).
