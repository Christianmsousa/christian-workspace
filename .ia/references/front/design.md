# Design

What a good screen is, and how to judge one. Read it when deciding composition or reviewing a render. Layout models are in [composition](composition.md), finish rules in [craft](craft.md).

## Brief

Before a non-trivial change, write these. Resolve facts from the code before asking.

| Field | Content |
|---|---|
| Task | what to create or change |
| Context | who uses it, when, for which outcome |
| Elements | required content, data, controls, states |
| Behavior | interactions and consequences |
| Constraints | existing components, tokens, permissions, viewports |
| Hierarchy | what to notice first, second, third |
| Invariants | behavior, state, API contracts, permissions, rules that must not change |
| Done | observable acceptance criteria, including visual evidence |

For a change to an existing screen, write it as a delta. Name the source of each material requirement (user request, current code, established pattern) and label assumptions and fixture data.

## Direction before decoration

Start from the task and the content, not from cards, gradients or a style.

- Every element helps the person locate, understand, decide or act; otherwise remove it.
- One dominant task per region; at most three levels of emphasis.
- Group by proximity first; add a box only when proximity is not enough.
- Do not show the same value or status twice on one surface.
- Explanations go behind an info icon, not in sentences or banners around the content.
- Keep the product's existing visual language. A UI task does not authorize a new palette, typeface, icon set or component system.

## Actions, density, responsiveness

- One clear primary action per decision context; destructive separated.
- Density follows the task: comparing many rows is compact; occasional, complex or touch use is comfortable. Do not equate quality with big headings and padding.
- Responsive design changes composition, priority or interaction, not only size. Decide what stays, wraps, collapses and moves; decide the intermediate width too.
- Nothing required lives only in a region that disappears.
- Test worst-case content: long names, large values, many rows, zero rows.

## Motion

The screen must work static. Motion exists for continuity, feedback or showing a real process. One dominant movement per event; short (micro feedback about 100 to 150 ms, local transitions 200 to 300 ms); interruptible; optional under reduced motion. No decorative movement in routine work.

## Content

Product copy is in the product's language, direct. Titles orient, descriptions explain impact or next step, buttons use clear verbs. Say what the system actually does.

## Honesty

Never draw a feature, state, field, metric or flow the product cannot produce. Every on-screen value that varies by account, record or day must trace to a field in the contract; if you cannot name it, it is invented. Demo data is fictional, adds up, keeps names consistent, and is realistic in length and volume. No real brands or people.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Card around every group | nesting duplicates what spacing says |
| Headings, data, help and actions at equal weight | no entry point |
| Gradients, shadows, glass or giant type with no reason | noise |
| Several primary-looking actions | no decision |
| Desktop layout that shrinks on small screens | no priority |
| Placeholder as label | disappears when needed |
| Dashboard assembled before the decisions are known | decoration with data |
| Short invented sample text | hides layout failure |
| Visual cleanup that changes behavior | silent regression |
| Overlap that hides information | depth must not cover content |

## Render inspection

Run on the rendered screen at real viewport size, with its surrounding chrome, before showing it to anyone:

1. Is there one evident focal point?
2. Is the reading path natural?
3. Does anything compete with the protagonist?
4. Are alignments intentional?
5. Are spacings consistent, including to the surrounding chrome?
6. Is any information redundant?
7. Is any component unnecessary?
8. Does it work without animation?
9. Does it show only what the product really does?
10. Is it consistent with the rest of the product?

Any "no" is fixed and inspected again. Code that compiles proves nothing visual.

## Evidence

### Kinds of finding

| Finding | Needs |
|---|---|
| Fact: clipping, overflow, cut text, missing state, off-scale value | one observation |
| Norm: contrast, target size, focus, accessible name, wrong role | one observation |
| Contract: data or action the back end does not have | one check against code |
| Judgment: weak hierarchy, wrong density, confused grouping, wrong family | two of: structure, purpose, screenshot |

The two-of-three bar is a precision trade-off chosen here, not research. When the axes disagree, ask the user: the screen's intent was never decided.

### Classes of claim

| Class | What it is | May justify a decision |
|---|---|---|
| N | accessibility requirement or ARIA pattern | mandatory |
| C | established interaction convention | yes; break only with a written reason |
| H | research-backed heuristic, strength stated | yes, with its limit |
| E | aesthetic, no causal evidence | no; only to generate alternatives |

"Modern", "clean", "premium" and "not modern enough" are not evidence. Name the element, viewport, state and failure.

## Verdicts

| Verdict | Rule |
|---|---|
| Pass | current evidence supports it for every applicable scenario |
| Fail | element, scenario, problem and correction recorded |
| Blocked | evidence unavailable; name the missing check |
| Not applicable | say why |

A capture never opened, or older than the last relevant edit, is blocked.

## Related

[Components](components.md), [accessibility](accessibility.md), [design-ui workflow](../../workflows/front/design-ui.md).
