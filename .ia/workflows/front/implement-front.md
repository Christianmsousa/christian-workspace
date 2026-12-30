---
description: Implement an approved front-end task in order (contract, data, states, screen, tests, render), copying the project's existing pattern.
---

# Workflow: implement-front

Input: a task from an approved plan, or a small change that needs none. Run by [`implementer-front`](../../agents/front/implementer-front.md).

## Steps

Each step ends with something checkable; do not start the screen before the data is real.

| Step | Do | Done when |
|---|---|---|
| 1 Reference | open the module the plan names; list what will be copied; read [`react-next`](../../stacks/react-next.md) if it applies | pattern path written down |
| 2 Contract | confirm endpoints, fields, errors, permissions in the back end or its contract | every value on screen has a source; gaps listed, not invented |
| 3 Data | types, mapper, service, key factory, one unit per read and write ([`data-and-states`](../../references/front/data-and-states.md)) | invalidation and errors handled |
| 4 States | decide every state ([`state-management`](../../references/front/state-management.md)) | none left implicit |
| 5 Screen | compose existing components ([`feature-structure`](../../references/front/feature-structure.md), [`components`](../../references/front/components.md), [`forms-and-modals`](../../references/front/forms-and-modals.md), [`navigation`](../../references/front/navigation.md), [`lists-and-drawers`](../../references/front/lists-and-drawers.md)) | open visual decisions go to [`design-ui`](design-ui.md) |
| 6 Accessibility and finish | names, keyboard, focus ([`accessibility`](../../references/front/accessibility.md)); craft rules touched ([`craft`](../../references/front/craft.md)) | |
| 7 Tests | [`testing`](../../references/front/testing.md) | they fail when the behavior is broken |
| 8 Verify | type check, lint, tests of touched files, then the screen in the browser | |

## Stop

The contract cannot support the task; a file outside the task must change; a product decision is missing. Report instead of working around.

## Report

```text
Changed: <file: one line each>
Pattern followed: <path>
Verified: <type check, lint, tests, screen>
Not verified: <items>
Contract gaps: <items>
Outside the task: <items>
```
