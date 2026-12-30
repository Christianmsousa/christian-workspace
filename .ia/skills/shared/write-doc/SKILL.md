---
name: write-doc
description: Use to create or update project documentation - endpoint or interface reference, concept (explanation), how-to guide or tutorial, following Diataxis. Includes the update checklist for changed fields, permissions, behavior or removed features.
---

# Write documentation

Create, rewrite or incrementally update documentation for an endpoint, a feature or a business domain. Input: `$ARGUMENTS` when the tool provides it.

Language, tone and formatting come from [`writing`](../../../references/shared/writing.md). The one rule that overrides everything here: **never write from memory**. Read the current code first; documentation errors come from describing what the code used to do, or what someone meant it to do.

## Pick the type

Every file belongs to exactly one of the four Diataxis types. Decide before writing.

| Type | The reader wants to | Contains | Does not contain |
|------|---------------------|----------|------------------|
| Tutorial | learn, starting from zero | one guided path with a visible result at each step | alternatives, exhaustive options |
| How-to guide | finish a specific task | preconditions, numbered steps, expected result | teaching of concepts |
| Reference | look up an exact fact | contract, fields, permissions, errors | opinions, history, rationale |
| Explanation (concept) | understand why | context, business rules, decisions, trade-offs | step-by-step instructions |

Signs that one file is doing two jobs: a reference that opens with three paragraphs of rationale; a how-to that explains the data model in the middle of step 3; a tutorial that offers "or you could also". Split it and link the two.

## Where the file goes

Follow the docs folder that already exists and its naming. Do not create a new kind of folder next to it. When the project has none, propose this map and wait for a yes:

```text
docs/
├── README.md                 index of everything
├── tutorials/                NN-title.md
├── guides/                   how-to-do-x.md
├── <domain>/
│   ├── README.md             index of the domain
│   ├── NN-kebab-case.md      reference: one file per route, screen or command
│   ├── concepts/             UPPER-CASE.md, one per subject
│   └── pending/              documented but disabled or not yet shipped
└── adr/                      decisions with rejected alternatives
```

Guides and tutorials sit at the top because they cross domains. A new domain folder is created together with its `README.md` and `concepts/`.

## Read the arguments

| Input | Means |
|-------|-------|
| `reference <name>` | document one route, screen, command or component |
| `concept <name>` | explain rules and decisions of a subject |
| `guide <name>` | how to do one task |
| `tutorial <name>` | learn a flow from scratch |
| `update <file>` | incremental change, go to "Updating an existing doc" |
| empty | ask, in one message: type, subject, and which module or code it covers |

## Before writing

Search the docs folder for the subject. If a file already covers it, update it; two documents about the same thing drift apart and both become untrustworthy.

For a **reference**:

1. Read the entry point (controller, route, handler, command, component) for method, path, permission and real parameters.
2. Read the input and output types for real field names, optionality and defaults.
3. Follow the execution path for every error it can raise.
4. Note conditional fields: what makes them appear or disappear.
5. If the feature is disabled or commented out, write it under `pending/` with the status banner below.

For a **concept**:

1. Read the services and domain objects that enforce the rules, and the tests that assert them.
2. Check for an overlapping concept doc and consolidate instead of duplicating.
3. List which reference docs depend on it.

For a **how-to**:

1. List the references and concepts the task touches.
2. List what the reader must already have configured.
3. Perform the steps, or trace them through the code, and record the real output of each.

For a **tutorial**:

1. State what the reader will have built at the end.
2. Assume no prior knowledge of the system.
3. Make every step runnable and verifiable on its own.

Whatever could not be confirmed is marked `unverified` in the doc or, better, left out and listed in the report.

## Templates

Omit any section that would be empty.

### Reference: HTTP endpoint

````markdown
# <Action + resource>

> Concepts: [NAME](./concepts/NAME.md)

## Endpoint
`METHOD /api/v1/resources/{resourceId}`

## Description
One or two sentences: what it does and any relevant side effect.

## Permission
`PERMISSION_A` or `PERMISSION_B`

## Parameters

### Path
- `resourceId` (string, required): which resource

### Query or body
- `field` (type, required or optional, default): what it means to the caller

## Request example

```http
METHOD /api/v1/resources/res-123
Authorization: Bearer {token}

{
  "field": "value"
}
```

## Response example (201 Created)

```json
{
  "id": "res-123",
  "field": "value",
  "created_at": "2026-01-15T14:30:00Z"
}
```

## Response fields
- `field`: what it represents; unit if numeric; values if it is an enum; when it is omitted

## Errors

| Status | When |
|--------|------|
| 400 | the specific rule that failed |
| 403 | the caller lacks the permission above |
| 404 | the resource does not exist in this scope |

## Notes
- Only what the sections above do not make obvious.
````

### Reference: component, hook, command or module

````markdown
# <Name>

One sentence: what it does and when to use it.

## Signature
```text
<the real signature, props or command line>
```

## Inputs
| Name | Type | Required | Default | Meaning |
|------|------|----------|---------|---------|

## Outputs and side effects
What it returns, emits, writes or invalidates.

## States and errors
What the caller sees while loading, when empty and on failure.

## Example
The smallest real use, copied from the codebase.
````

### Explanation (concept)

````markdown
# <Subject, as a noun>

## Related references
- [NN-name](../NN-name.md): one line

## Context
Where the problem comes from and why this model exists.

## Business rules
Invariants, states and transitions, decision tables.

| Condition A | Condition B | Result |
|-------------|-------------|--------|
| true | omitted | behavior X |

## Worked example
A real situation with data before and after.

## Design decisions
What was chosen and why. Trade-offs that the reader will otherwise question.

## Known limitations
What is not handled, and what would change that.
````

### How-to guide

````markdown
# How to <specific task>

## Preconditions
- What must exist or be configured first.

## Steps

### 1. <Verb + object>
What and why, in one or two sentences.

```http
POST /api/v1/...
```

Expected result: `201 Created`, and what to keep for the next step.

### 2. <Verb + object>

## Check it worked
How the reader confirms the outcome.

## If something fails
| Symptom | Cause | Fix |
|---------|-------|-----|

## See also
- [reference](../<domain>/NN-name.md)
````

### Tutorial

````markdown
# <What you will build>

## What you will learn
One sentence.

## Prerequisites
- The minimum list.

## Step 1: <name>
What you are doing and why it matters for the result.

Expected result: what appears now.

## Step 2: <name>

## Final result
What was built and how to verify it.

## Next steps
- Guides and concepts that continue from here.
````

### Status banner for disabled features

````markdown
> **Status: disabled.** <Where it is turned off>.
> When re-enabled: move this file out of `pending/`, number it and remove this banner.
````

## Show how the data changes

For anything that writes state, an abstract description is not enough. Start with one line of context ("After receiving 50 more units on 2026-02-01"), then show the rows or the object before and after, then say which rule produced the difference. When history is preserved by closing one record and opening another, show both.

```text
before
| id | item_id | quantity | unit_cost | ended_at |
| 1  | A       | 100      | 10.50     | null     |

after
| id | item_id | quantity | unit_cost | ended_at   |
| 1  | A       | 100      | 10.50     | 2026-02-01 |
| 2  | A       | 150      | 11.33     | null       |
```

A reference for a write operation also states what else it affects: queues, caches, audit records, notifications, other modules.

## Link both ways

| From | Must link to |
|------|--------------|
| Reference | the concept that explains it, at the top |
| Concept | the references it governs, at the top |
| How-to | every reference and concept it uses, under "See also" |
| Tutorial | guides and concepts, under "Next steps" |

Add one line to the folder `README.md` for every new file. An unlisted document is not found.

## Updating an existing doc

1. **Identify the change**: which file, which code change motivated it (field added or removed, permission, behavior, removal), which concept docs also mention it.
2. **Read the current code** for each fact you will touch.
3. **Change only what changed.** Do not rewrite correct sections; it hides the real edit in the diff.
4. **Apply the checklist** for the type of change.

New field:
- [ ] Added to the field list and to every example.
- [ ] If conditional, says when it is omitted.

Removed or renamed field:
- [ ] Removed from the field list and examples.
- [ ] Searched the whole docs folder for the old name.

Permission changed:
- [ ] Permission section and 403 row updated.
- [ ] Any per-role behavior table updated.

Behavior changed:
- [ ] Description, notes and examples match the new output.
- [ ] The business rule in the concept doc matches.

Feature disabled:
- [ ] File moved to `pending/` (not deleted) with the banner.
- [ ] Links and indexes pointing to it updated.

5. **Verify links** in both directions; no link may point to a file that is not there.

## Writing rules for docs

- No emojis, no marketing or filler openings ("In this document we will...").
- No empty sections and no "TBD" blocks.
- Titles in sentence case and descriptive: "Cost update on stock entry", not "Solution".
- Contracts, not implementation: show JSON and signatures, not the body of a class.
- Examples use the real field names read from the code, with invented but plausible values. Never real customer or personal data.
- JSON and tone follow [`writing`](../../../references/shared/writing.md#everything).
- Dates in ISO format.
- Plans and future work do not go into a reference; put them in the concept doc under "Known limitations".

## Common mistakes

| Mistake | Instead |
|---------|---------|
| Writing from the plan or the ticket | read what was actually merged |
| Only the success response | every error the path can raise |
| Field list that repeats the field name ("`name`: the name") | say what it means, its limits and when it is absent |
| Copying a rule into several docs | one concept doc, the others link to it |
| Rewriting the file for a one-field change | a small, reviewable edit |
| Documenting a planned field as existing | leave it out or mark it under `pending/` |

## Report

```text
Files: <created or updated, with paths>
Changes: <short list>
Related docs checked: <list or none>
Unverified or missing: <list or none>
```
