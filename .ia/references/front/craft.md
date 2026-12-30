# Craft rules

Small exact rules a screen can break while still looking designed. They are measured, not judged: screenshots at half scale show none of them. Read by symptom.

## Mandatory five

A screen or component that breaks one is not done. Everything else here is a review item.

1. Nested corners are concentric.
2. Adjacent click targets leave no dead zone.
3. Positions and sizes sit on whole pixels.
4. Numbers that line up use tabular digits.
5. One shadow recipe per elevation, one light direction.

A recorded product decision wins over a rule from a catalog; list the conflict instead of silently applying either.

## By symptom

| Symptom | Section |
|---|---|
| Inner corner looks fatter or thinner than outer | Nested geometry |
| Clicking between two items does nothing; label not clickable | Hit areas |
| Submenu closes while moving to it | Hit areas |
| Group reads as two, or two as one | Spacing |
| Column of prices does not align | Type and numbers |
| Every card has its own shadow | Color and depth |
| Current item blinks; sidebar toggle jumps | Navigation marks |

## Nested geometry

```text
inner radius = outer radius - distance
distance     = parent padding + parent border + child margin
```

- Outer 12, padding 4: inner 8. Add a 1 px border: distance 5, inner 7.
- If the result falls below half the outer radius, hold it at half.
- Pill inside pill stays pill. A radius at 0.35 to 0.49 of the height reads as a mistake: use a true pill or clearly less.
- Focus ring radius = element radius + ring offset. A parent with hidden overflow clips the ring.
- The rule holds in every frame of a transition; do not animate the radius to catch up.

## Hit areas

The drawn size and the hit area are two rectangles.

| Context | Minimum |
|---|---|
| Pointer | 24 x 24 CSS px, or a 24 px circle that touches no other target (WCAG 2.5.8) |
| Recommended | 44 x 44 |
| Touch | about 48 x 48 |

- Stacked or lined-up items: build the gap as item padding, not list `gap`. If the visual gap must stay, extend each item with an empty pseudo-element. Exception: distinct objects such as separated cards.
- The label belongs to the target, for navigation as well as checkboxes.
- Small icon: keep the visual size, grow the area with padding or a negative-inset pseudo-element.
- Clickable row with a button inside: never nest buttons or links; stop propagation or use a stretched link with the control above it.
- Hover submenu: keep a safe triangle from the pointer to the submenu; a hand-written `mouseleave` is not enough.
- No destructive control that appears only on hover under a pointer already heading there. Prefer always visible; or reveal only a "more" button that opens a menu.
- A toggle never moves because of its own action.

## States never shift layout

Change color, background or shadow, not weight, border width, size or case. Reserve bold width; use a transparent border at rest. Scope hover styles to devices with hover. Press feedback within 200 ms; scale, if any, about 0.96 to 0.98.

## Spacing

- Inside is smaller than outside. A label sits closer to its field than to the previous one; a section title closer to its content than to the group above.
- Judge the **visible** gap, not the box gap: line height adds invisible space around text.
- Ladder, each step visibly larger: label to field, field to field, section title to content (not smaller than field to field), group to next section title (about 1.5 times the previous).
- Container padding is at least the gap between its children (except edge-to-edge media and dividers).
- One scale, multiples of 4 with 2 for hairlines. Values such as 7 or 159.5 are leftovers.
- Text of different sizes in a row aligns on the baseline; small text inside a badge is centred.
- Row with icon, title and support line: the text block, icon and trailing glyph share one centre line; inner text gap < icon gap < row padding.

## Icons in holders

Check the drawing against its box, then against the holder (more than 0.5 px off centre is a defect), then visual weight (nudge at most 1 px, in the holder component). One icon set; icon-only controls have names; meaningful icons have 3:1 contrast.

## Type and numbers

- Tabular digits (`tabular-nums`) for prices, quantities, totals, date columns, timers, changing counters; columns right-aligned.
- Same number of decimals within a context. A number and its unit never wrap apart (non-breaking space).
- One-character ellipsis, not three dots. Balance title wrapping.
- Inputs on mobile web use 16 px or more, or some browsers zoom on focus. No text below about 11 px.
- No weight under 400 at interface sizes; at most two typefaces.
- Text that can be long truncates inside a flex child with `min-width: 0`.

## Color and depth

- All shadows share x = 0 and positive y; a fixed set of elevations, one recipe each; blur about twice the offset; tint toward the surface hue.
- Border or shadow to separate a surface, not both.
- Field boundaries need 3:1; decorative card dividers may be faint.
- Text tokens must pass 4.5:1 on the darkest surface they sit on (zebra or selected rows), not only on white. Placeholders too.
- No neutral grey text on a colored background: use a darker tone of that hue.
- Change a failing token at its definition, not at each use, and show the result before adopting it.
- Images reserve their space before loading.

## Navigation marks

- Hover and "you are here" are different marks; hover elsewhere never moves the current mark.
- One marker element travels between items (transform only, under 300 ms, interruptible; jumps with reduced motion).
- One marker style per list: edge bar for flat lists, guide rail for trees, numbers or checks for steps.
- The sidebar toggle is anchored to the shell, not to the panel that moves.

## Code searches

| Rule | Search for |
|---|---|
| Dead zone | `gap-` or `space-y-` on containers of links or buttons |
| Small icon button | 16 to 24 px sized buttons with no padding |
| Layout shift | `hover:font-`, `hover:border-2`, bold on selected |
| Focus removed | `outline-none` without `focus-visible` |
| Hover-revealed action | `group-hover:` toggling opacity or visibility |
| Animation cost | `transition-all`, long durations |
| Overflow | `truncate` without `min-w-0` on the flex parent |
| Numbers | price or quantity cells without `tabular-nums` |
| Double submit | mutation buttons without pending state |
| Sticky hides focus | sticky bars without scroll padding |
| Nested radius | rounded child inside rounded padded parent: compute |

Adapt to the styling tool in use. Open each hit and drop false positives before counting.

## Related

[Accessibility](accessibility.md), [composition](composition.md), [audit workflow](../../workflows/front/audit.md).
