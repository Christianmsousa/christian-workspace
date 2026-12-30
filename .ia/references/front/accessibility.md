# Accessibility

Target: WCAG 2.2 level AA. Read it when building or reviewing anything interactive. Cite a criterion only when sure of its number and content; otherwise report the problem without one. A criterion recalled from memory can be reported but should be confirmed on the W3C page before it blocks a release. Legal requirements vary by country; do not claim a level is required by law without checking.

## Check first

Most automated failures are: low text contrast, image without alternative text, field without label, link without a name, icon button without a name, page without a language. ARIA added without its keyboard behavior makes things worse.

## Criteria that decide most screens

| SC | Requirement | How to test |
|---|---|---|
| 1.1.1 | Images have a text alternative; decorative ones are hidden | rule, then read the text |
| 1.3.1 | Headings, lists, table headers and labels exist in markup | screen reader |
| 1.3.4 | Orientation not locked | rotate |
| 1.3.5 | `autocomplete` on personal-data fields | rule |
| 1.4.1 | Color is never the only carrier | greyscale capture |
| 1.4.3 | Text 4.5:1; large text (18 pt, or 14 pt bold) 3:1 | checker |
| 1.4.4 | Text resizes to 200% | browser zoom |
| 1.4.10 | No two-direction scroll at 320 CSS px (data tables excepted) | narrow viewport |
| 1.4.11 | Controls, meaningful icons, focus indicators 3:1 | measure |
| 1.4.12 | Survives increased text spacing | bookmarklet |
| 1.4.13 | Hover or focus content is dismissible, hoverable, persistent | by hand |
| 2.1.1, 2.1.2 | Everything by keyboard, no trap | Tab through |
| 2.1.4 | Single-character shortcuts can be turned off or are focus-only | review hotkeys |
| 2.2.1 | Time limits adjustable | session and timers |
| 2.4.2 | Descriptive page title | |
| 2.4.3, 2.4.7 | Logical, visible focus | Tab through |
| 2.4.11 | Focused element not entirely hidden by sticky bars or toasts | Tab with them open |
| 2.5.1 | Path or multipoint gestures have a single-pointer alternative | |
| 2.5.3 | Accessible name contains the visible label | rule |
| 2.5.7 | Drag has a non-drag alternative | reorder by click and keyboard |
| 2.5.8 | Targets 24 by 24 CSS px or spaced | measure |
| 3.1.1 | Page language set | rule |
| 3.3.1 to 3.3.3 | Errors in text, fields labeled, correction suggested | submit wrong data |
| 3.3.4 | Legal, financial or data submissions reversible, checked or confirmed | walk the flow |
| 3.3.7 | No redundant entry in one session | multi-step |
| 3.3.8 | Sign-in allows paste and password managers | |
| 4.1.2 | Custom widgets expose name, role, value | screen reader |
| 4.1.3 | Status changes announced without moving focus | screen reader |

## Keyboard and roles

Use the native element first. A role added without its keys is worse than no role.

| Pattern | Roles and states | Keys |
|---|---|---|
| Dialog, drawer | `dialog`, `aria-modal`, labelled | Tab cycles inside; Esc closes |
| Alert dialog | `alertdialog`, described by the message | as dialog; focus the safe choice |
| Tabs | `tablist`, `tab` with `aria-selected`, `tabpanel` | arrows move; Home, End; Tab goes into panel |
| Combobox | `combobox`, `aria-expanded`, `aria-activedescendant` | focus stays in input; arrows move highlight; Enter accepts; Esc closes then clears |
| Listbox | `listbox`, `option`, `aria-selected` | arrows; Space toggles in multiselect; type-ahead |
| Menu button | `aria-haspopup`, `aria-expanded` | Enter or Space opens; arrows; Esc returns focus |
| Toolbar | `toolbar`, label | one tab stop; arrows inside |
| Switch | `switch`, `aria-checked` | Space |
| Accordion, disclosure | button with `aria-expanded` | Enter or Space |
| Grid | `grid`, `gridcell`, `aria-sort` | arrows; Enter edits; Esc leaves |
| Tree | `tree`, `treeitem`, `aria-expanded` | Right opens, Left closes, Up, Down |
| Tooltip | `tooltip`, `aria-describedby` | Esc dismisses; no interactive content |

A list of destinations is navigation with links and `aria-current="page"`, not a `menu`.

## Focus

- Opening a dialog moves focus inside (first control, or a focusable title for long content); the page behind is inert.
- Closing returns focus to what opened it, or to its logical neighbor if it is gone, never to the top of the page.
- Always a visible ring for keyboard focus (`:focus-visible`); never remove outline without a replacement.
- On client-side route change, move focus to the main heading or announce the title.
- Anything shown on hover is reachable by focus; no action exists only on hover.

## Announcements

- A toast never takes focus. `role="status"` for confirmations, `role="alert"` for urgent ones; insert after load so it is announced.
- Do not auto-dismiss information the person needs to act on.
- A loading region has `aria-busy`; decorative placeholders are hidden from assistive technology.
- After search or filtering, announce the result count without moving focus.

## Form errors

- Invalid field: `aria-invalid="true"` and `aria-describedby` pointing to its message.
- On submit, focus the first invalid field, or a summary linking to each when there are many.

## Motion

Honor `prefers-reduced-motion`; the interface stays understandable without motion.

## Manual pass

Automated checks find only part of the problems, not focus order, traps, weak alternative text or announcements.

1. Tab through the whole flow: reachable, ordered, visible, never trapped or covered.
2. Open and close every overlay; note where focus goes and returns.
3. Submit a form with errors: where is focus, what is read.
4. Zoom to 200% and narrow to 320 px.
5. One screen-reader pass on the main task.

Report anything not exercised as not verified, never as passing. The most a review says is "no finding in what was checked", followed by what was not.
