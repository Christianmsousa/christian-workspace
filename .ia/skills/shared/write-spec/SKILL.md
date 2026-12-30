---
name: write-spec
description: Use to write or update a spec or its FAQ - when it is worth one, naming, frontmatter, section order, FAQ and acceptance criteria rules. A spec is transient design intent; durable decisions go to an ADR.
---

# Write a spec

Write or update a spec, a subspec or its FAQ. Input: `$ARGUMENTS` when the tool provides it. Write it only when the user asks.

A spec lives between the decision to build and the end of implementation. It is not system documentation: durable decisions go to an ADR and shipped behavior goes to the docs ([`write-doc`](../write-doc/SKILL.md)). It is also the most expensive document to get wrong, because code is written from it.

Write for a developer who was not in the conversation: purpose, rules and consequences must be clear without asking. Write in the user's language, headings included, unless the project's existing specs use another one.

## Is a spec needed

| Situation | Spec |
|-----------|------|
| Invariants that are not obvious from the code | yes |
| A contract with several edge cases | yes |
| A flow that crosses modules or external systems | yes |
| A change that repeats an existing pattern | no, the plan is enough |
| A decision with rejected alternatives and no new behavior | no, write an ADR |

## Before writing

1. Read the existing specs of the module, to follow their form and not contradict them.
2. Read the code the feature touches; a rule that already exists is cited, not reinvented.
3. List the open product questions. Ask them together, or state a recommended answer and mark it as an assumption.

## File

Use the project's spec folder (for example `.spec/<module>/`). Name: `YYYY-MM-DD-slug.md`, with the creation date. Subspecs go in a folder with the same name without the extension.

```yaml
---
feature: feature-slug
module: module-name
status: active
created: YYYY-MM-DD
updated: YYYY-MM-DD   # set on every significant change; omit until the first one
---
```

## Section order

Skip an optional section; do not leave it empty.

1. **Purpose**: why the spec exists and what problem it solves. Two short paragraphs at most.
2. **Market benchmark** (optional): only when a design decision needs an external reference. Sources cited.
3. **Business rules**: invariants the code must preserve, written as rules, not as implementation. Include states, transitions, permissions and what happens to history.
4. **Storytelling** (optional): a real-life case that anchors the rules, useful for state transitions or two worlds that coexist.
5. **Subspec structure**: only when there are subspecs; one line each, with what it covers.
6. **Expected files**: tree annotated `[NEW]`, `[CHANGE]`, `[REMOVE]`.
7. **FAQ**: questions a reasonable developer would ask before implementing.
8. **Acceptance criteria**: table of area and verifiable criterion.

For front features, the business rules also cover user and moment, screen states (loading, empty, error, success, partial, no permission) and behavior that must be preserved.

## Template

````markdown
---
feature: order-cancellation
module: orders
status: active
created: 2026-01-15
---

# Order cancellation

## Purpose
Today an order cannot be undone once paid, so support edits the database by hand.
This spec defines who can cancel, until when, and what happens to stock and payment.

## Business rules
An order can be cancelled while it is not shipped. Cancelling never deletes the order:
it changes its status and records who did it, when and why. Reserved stock is released
in the same operation.

## Expected files
```text
orders/
  CancelOrder            [NEW]
  Order                  [CHANGE: status transition]
```

## FAQ

### Can a partially shipped order be cancelled?
No. Only the whole order can be cancelled, before any shipment exists. Partial
cancellation is a different flow with its own refund rules.

## Acceptance criteria

| Area | Criterion |
|------|-----------|
| Rule | cancelling a shipped order returns 409 and changes nothing |
| History | the cancellation record keeps author, time and reason |
````

## Writing a business rule

A rule states what is always true, in product terms, and survives a rewrite of the code.

| Implementation description (avoid) | Rule |
|-----------------------------------|------|
| The service calls `updateStatus` and then saves | A cancelled order never returns to an open state |
| Add a flag to the table | Each sale keeps the price that was valid when it was made |

For each rule ask: what happens at the limit, when the value is missing, when two people act at once, and when the caller has no permission.

## Style

Short sentences, one idea per paragraph, no emojis. Bold only in titles. Bullets only in checklists and file lists; rules and FAQ answers are prose. Tables only for structured comparisons (benchmark, decision table, acceptance criteria). Code only for contracts (HTTP, JSON, SQL, signatures), formatted per [`writing`](../../../references/shared/writing.md#everything).

## FAQ

Each question is a real doubt, phrased as the developer would ask it. Answers are prose, 2 to 5 sentences, no bullets or tables. A longer answer is a rule that is missing from the business rules section. Out-of-scope features belong to their own spec.

Question prompts that usually expose gaps: what about existing data; who can do this; can it be undone; what if it is done twice; what if the external system is down; what does the user see while it happens.

## Acceptance criteria

Every criterion is verifiable by a test or an observation. "Works correctly" is not one; "returns 400 when the reason is empty" is. Cover each business rule at least once, and the failure cases, not only the success path.

## Does not belong

| Content | Where it goes |
|---------|---------------|
| Which method or variable to use | the code |
| Conversation and session history | the PR or commit |
| Rejected alternatives with trade-offs | an ADR |
| Unchanged behavior already documented | the docs |
| Task sequence and owners | the plan in `plans/` |

## Updating a spec

Change the rule where it lives instead of appending a note that contradicts it. Set `updated`. When implementation shows a rule was wrong, fix the spec and say so to the user. When the feature ships, move lasting rules to the docs, decisions to an ADR, and change `status`.

## Before delivering

- [ ] A reader outside the conversation understands why, what and the consequences.
- [ ] Every rule is testable and has at least one criterion.
- [ ] No open question is hidden; assumptions are marked.
- [ ] File names and symbols cited exist, or are marked `[NEW]`.
