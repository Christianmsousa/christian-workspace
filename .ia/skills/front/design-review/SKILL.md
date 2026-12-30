---
name: design-review
description: Review a built screen or component for composition and component defects on three axes (structure, purpose and contract, screenshot), with evidence and a concrete correction. Use after building or changing a screen, panel, drawer, modal or form. Not for planning something unbuilt (use design-plan).
---

# Front design review

"Nothing is clipped" is not validation. Report what can be acted on without discussion.

## Level and axes

| Level | Runs |
|---|---|
| 1 Local adjustment | structure axis on affected items |
| 2 Component or screen | three axes, then the [`design-critic`](../../../agents/front/design-critic.md) |
| 3 Flow | three axes per screen, critic once on the whole |

| Axis, in this order | Input | Finds |
|---|---|---|
| Structure | DOM and source | spacing and token drift, overflow, target size, missing states, wrong element |
| Purpose | brief and contract | repeated data, invented fields, action without owner, wrong family |
| Visual | screenshot at real size | dominance, grouping, rhythm, alignment |

## Method

1. State level, routes, viewports, states, and whether data is real or fixture.
2. Structure pass with the checklist below. Confirm every component you cite still exists.
3. Purpose pass.
4. Visual pass: squint first, then the [inspection](../../../references/front/design.md#render-inspection). Open every capture.
5. Apply the [evidence rules](../../../references/front/design.md#evidence): facts, norms and contract gaps stand alone; judgments need two axes; disagreement becomes a question.
6. Levels 2 and 3: run the critic without your rationale.

## Checklist: screen

Mechanical (facts):

- [ ] Vertical key lines per region at most 3 or 4
- [ ] Gaps and padding on the scale
- [ ] No surface nesting of 3 or more without change of function
- [ ] At most 3 emphasis levels and one dominant task per region
- [ ] No [repeated value or status](../../../references/front/design.md#direction-before-decoration)
- [ ] Targets legal and not crowded
- [ ] Gap inside groups smaller than between
- [ ] Content fits its container; no clipping or cut labels
- [ ] Nothing required only in a region hidden at narrow width

Contract:

- [ ] Every value shown or collected exists in the back end
- [ ] No invented mode, field or step; every action has a consequence
- [ ] Family matches the task; copy says what the system does

Judgment:

- [ ] Squint test passes; one primary per decision; destructive separated
- [ ] Density differentiated; containers and elevation justified
- [ ] Stable row rhythm; grouping survives at tablet width
- [ ] Layout model is the planned one, or the change was deliberate

Norms: visible logical focus; status not by color alone; names on icon controls; labels and errors associated; contrast in default, hover, disabled and focus.

## Checklist: each touched component

- [ ] Height from the ladder, padding proportional, fixed icon slots
- [ ] Concentric corners, one elevation per layer
- [ ] All applicable states designed, including first-use empty apart from no results
- [ ] Hover never the only affordance; selected, hover and focus differ
- [ ] Disabled reason reachable
- [ ] No duplicate of an existing field, select or notice
- [ ] Persistent labels; blur validation; tabular right-aligned numbers
- [ ] Trigger owns loading; waits have an exit; failure says what happened
- [ ] Destructive: undo if reversible, named confirmation if not

## Output

```text
Level: <n>
Checked: <what, viewports, states, data>

DEFECTS
  <region> > <element> (viewport, state)
  Axis: <which>   Kind: fact | norm | contract | judgment   Class: N | C | H | E
  Problem: <observed, with measured value and threshold>
  Correction: <specific to this element>

OBSERVATIONS   single-axis judgments, not defects
QUESTIONS      axes disagree
NOT CHECKED    blocked checks and why
```

If nothing is found, say so and what was checked. Do not redesign: a restructure is a new plan and needs agreement. A finding is a case, not a new rule; propose a rule only after it recurs on three screens, and let the user decide.
