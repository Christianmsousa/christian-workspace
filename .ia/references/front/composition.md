# Composition

How a surface is divided and read. Choose the layout model **before** the first line of markup: a composition chosen after the content is placed is only the shape the content happened to take. Evidence classes (N norm, C convention, H heuristic, E aesthetic) are defined in [design](design.md#evidence).

## Layout models

| Model | Use when | Avoid when | Narrow behavior |
|---|---|---|---|
| List and detail | scan a set, consult one item without losing the set | detail is long-form authoring | list hides, detail gets a back control |
| Supporting pane | side context consulted while working | side content is really a toolbar | pane is lost first, so nothing required lives there |
| Split view | triage: find, check, act | the full record is needed (link to it) | stack or navigate |
| Content with summary rail | multi-step transaction with a running total | no persistent context | rail becomes a summary block; required items move with it |
| Single-focus panel | the system owns the next move and the person waits | the person must choose | already single |
| Drawer, one column | view and edit one record beside its list | two unrelated tasks | full screen |
| Single page | short action | real dependency between stages | |
| Stepped flow | later choices depend on earlier ones | independent fields | |
| Table with footer | compare and operate on records | items read one by one | prioritize columns |
| Feed | many peer items, "which one" | comparison across attributes | one column, designed on purpose |
| Modular grid | heterogeneous blocks that must feel like one system | three blocks or fewer | |
| Hero | one decision or result | operational screens | |

### Choosing

Answer in order; the first clear answer picks the model.

1. Is there context that must never leave the screen? Summary rail or supporting pane.
2. Is the task comparing records? Table.
3. Choose one from a set, then work on it? List and detail.
4. Does the system own the next move? Single-focus panel.
5. One record to read and edit? Drawer.
6. A sequence with real dependency? Steps; otherwise a single page.
7. Peers with no comparison? Feed.

If two answers tie, the screen has two dominant tasks. Split it or drop one; do not pick a model that hides the conflict. Alternatives are real only when they name different models.

Single-focus rules: one status mark, one sentence, at most a few data pairs, one exit. A wait without an exit traps the person.

## Hierarchy and dominance

- One focal point per region; one dominant task. A region with none is entered at random.
- At most three levels of strong emphasis.
- Build it with scale, contrast, position and space, in that order, before any decoration.
- Secondary elements are quieter, not merely smaller. Fix competition by quieting the competitor, not by enlarging the winner.
- Weight comes from size, contrast, saturation, density and isolation. A small saturated element often outweighs a large grey one.
- A repeated value destroys hierarchy ([rule](design.md#direction-before-decoration)).

**Squint test:** blur the screen until text is unreadable. The dominant region, action hierarchy and major groups must still be visible.

## Grouping (Gestalt, H, strong)

Order of strength: connectedness, then common region, then proximity, then similarity. When a screen reads wrong, remove the stronger cue that contradicts the intended grouping.

| Principle | Practical rule |
|---|---|
| Proximity | gap inside a group is smaller than between groups; equal gaps mean no group |
| Common region | a box only when proximity is not enough; otherwise it is redundant |
| Similarity | one accent color has one meaning per region |
| Connectedness | a stray divider touching two unrelated blocks joins them |
| Figure and ground | overlays need a scrim or edge; a selected row must not look further back |
| Common fate | things that move together belong together |
| Isolation | what differs is seen first; it works once per region |

Recheck grouping at every viewport: a group held by space at desktop can dissolve at tablet width.

## Alignment, rhythm, density

- Few vertical key lines: more than three or four per region looks messy even when each element is "correct".
- Repeated rows hold one rhythm from the spacing scale.
- Geometric and perceived centres differ for triangles, chevrons and descenders; correct inside the component.
- Density follows the task: repeated operational work is compact; complex or destructive decisions get space. Uniform density is the failure; contrast a dense work region with a calm summary.
- Whitespace explains relationships. An operational screen made artificially sparse is worse.
- Jump at least two steps of the type scale to signal a difference; adjacent steps read as noise.

## Generative strategies

Balance (asymmetrical leads the eye; symmetrical suits ties), deliberate pattern break (at most one per repeated field), counterpoint between dense and calm regions. Golden ratio, rule of thirds, rule of odds and bento grids are class E: they may suggest an alternative and may never justify one. Arbitrary tilt or offset to look dynamic reads as a bug.

## Mechanical measures

Run these first; each failure is a fact.

| Measure | Threshold |
|---|---|
| Distinct vertical key lines per region | more than 3 or 4 is suspect |
| Gaps and paddings on the spacing scale | any off-scale value |
| Nested surfaces with no change of function | 3 or more |
| Strong emphasis levels per region | more than 3 |
| Dominant task per region | 0 or 2 |
| [Repeated values](design.md#direction-before-decoration) | any |
| Group gap ratio | inside must be smaller than between |
| Content height against its container | overflow or pushed footer |

No composite "aesthetic score": published metrics explain at most about half of human ratings.

## Diagnostic order

When something is wrong and unnamed: squint; count emphasis levels; count key lines; compare gaps inside and between groups; look for repeated data; check nesting depth; compare the weight of the two competitors; recheck at tablet width. Most of the time the answer is removal.

## Related

[Design](design.md), [craft](craft.md), [UX laws](ux-laws.md).
