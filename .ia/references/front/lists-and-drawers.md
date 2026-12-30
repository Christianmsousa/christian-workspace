# Lists, tables, drawers and pending changes

Read it before designing a record list, a detail drawer, or a screen where additions and removals are saved together.

## Before drawing a block

Search the shared components for the one that already does the job. A hand-made substitute is a defect.

## Table, list or cards

| Task | Use |
|---|---|
| Locate, compare, operate on records | table |
| Records read one at a time as summaries | cards or list rows |
| People to pick or remove | list of person rows with a search on top |
| Events over time | timeline grouped by date |

Table rules:

- First column is a human-readable identifier. Order columns by the task, not by the payload.
- One value per cell. Numbers right-aligned with tabular digits; headers follow their data.
- Search and filters sit above the table; totals or pagination below it.
- Row actions are discoverable without dominating the data.
- Check that column widths plus padding fit; a clipped last column is a common defect.
- On narrow screens keep essential columns and scroll the rest predictably; do not turn a comparison table into unrelated cards.

Card list rules: stable spacing between cards, its own scroll area inside an overlay, filters next to the search, totals fixed outside the scroll.

## Drawer anatomy

```text
header   record identity: title, status, one line of context, main value
tabs     summary, related data, history (only if they have content)
content  the only scrolling region
footer   one or two actions; none on a read-only tab
```

- Wide enough for the densest tab; a narrow drawer that forces wrapping is worse than a wide one.
- No explanatory banners; use state, a status chip or an info icon.
- The header and tabs are where values get repeated most; apply the [no-repeat rule](design.md#direction-before-decoration).
- History uses one timeline pattern everywhere: title, detail, "author and time".
- Printing or exporting shows a preview and a format choice before running.
- A long list shows everything with scrolling or pagination, not a "see more" that hides the real volume.

## Entity, occurrences, ledger

When a record has many dated occurrences that each hold many lines, give each level its own view: the records, the occurrences (each opening with its own tabs), and a cross-occurrence log of lines with period and type filters. Totals that only make sense inside one occurrence stay there.

## Pending changes (add and remove, then save)

Principles: the current list comes from the server; local edits are **deltas**; the view is derived as `current - removed + added`; nothing is applied until Save.

| Model | Shape | Use when |
|---|---|---|
| Flags in the form array | `{ ...item, isNew, isToDelete }` | small list, new items have editable, validated fields |
| Separate delta list | `{ id, label, action: 'add' or 'remove' }` | large or paginated list from its own query |

Layout:

```text
search or filter
current list        server items not marked, plus new ones (each with "remove")
marked for removal  only when not empty (each with "undo")
add control         button or picker, with count when there is a limit
```

Delta operations:

```ts
function markForRemoval(changes: Change[], id: string, label: string): Change[] {
  const wasPendingAdd = changes.some((c) => c.id === id && c.action === 'add')
  const rest = changes.filter((c) => c.id !== id)
  return wasPendingAdd ? rest : [...rest, { id, label, action: 'remove' }]
}

function undo(changes: Change[], id: string): Change[] {
  return changes.filter((c) => c.id !== id)
}
```

Rules:

- Removing an item that was only pending just drops it.
- Adding an item marked for removal cancels the removal.
- A marked item never appears in both lists.
- Reject duplicates on add.
- Check limits before add **and** before undo (undo can exceed a maximum). Say why a control is blocked.
- Search acts on the current list; the catalog for adding is a separate query.
- On save: removals first, then additions, then updates. Report a partial failure and keep what was not applied as pending.
- Closing with pending changes asks first.

Test: each operation, limits, duplicate, order of calls on save, partial failure.

## Checklist

- [ ] Every block maps to an existing component, or the gap is reported
- [ ] One scroll region per overlay
- [ ] Empty, no results, loading and error decided for each list
- [ ] Longest realistic names and values do not break rows
- [ ] Pending changes are visible and undoable before saving
