---
name: new-feature
description: Scaffold a front-end feature, modal or API integration in the project's existing shape (types, service, query keys, hooks, schema, screen, overlay, tests). Use when creating a new screen, create or detail modal, or service with hooks. Not for small edits to existing code.
---

# New front-end feature

The scaffold does not decide the visual composition.

## Before creating

1. Is there an approved plan? More than two files or a new contract needs [`plan-feature`](../../../workflows/shared/plan-feature.md).
2. UI in scope: run [`design-plan`](../design-plan/SKILL.md).
3. Confirm fields, filters, tabs, permissions and endpoints in the contract. Do not leave them for after.
4. Open the closest existing module and copy its shape ([`feature-structure`](../../../references/front/feature-structure.md)). Its conventions beat this list.

State what you are creating: full feature, overlay only, or service and hooks only.

## Order

| # | Create | Guide |
|---|---|---|
| 1 | request, response and domain types with a mapper | [`data-and-states`](../../../references/front/data-and-states.md) |
| 2 | endpoints, service, service accessor | [`new-api-integration`](../new-api-integration/SKILL.md) |
| 3 | query-key factory, error messages | same |
| 4 | one hook per read and per write, with invalidation | same |
| 5 | schema, derived type, step subsets | [`forms-and-modals`](../../../references/front/forms-and-modals.md) |
| 6 | screen logic, then screen and components | [`state-management`](../../../references/front/state-management.md) |
| 7 | overlays: shell plus logic unit | below |
| 8 | tests | [`write-tests`](../write-tests/SKILL.md) |

## Overlay types

| Type | Files | Behavior |
|---|---|---|
| Create | shell, logic, fields or `steps/`, success step if it helps | step schemas; reset after close |
| View | shell, logic (fetch, tabs), `tabs/` | loading and error inside the frame; no footer |
| View and edit | view plus `'view' or 'edit'` mode | edit action gated by permission; footer only in edit; close returns to view |

Before generating: why an overlay rather than a page; hierarchy of header, content and footer; primary action; narrow-screen behavior; width chosen from the content, using only options the modal component has.

## Conventions

- Named exports, index per folder, filenames matching exports exactly.
- Existing shared components, form fields and icons only.
- Copy in the product's language.
- Freshness settings like the sibling modules.

## Done when

- [ ] Type check, lint and tests of the new files pass
- [ ] All states render; open, submit, fail, close and reopen exercised
- [ ] Rendered at the planned viewports, or the blocker stated
- [ ] A production build passes if new paths were added and no dev server would be disturbed (casing errors can hide locally)

Report files created, pattern copied, and contract gaps.
