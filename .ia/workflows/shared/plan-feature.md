---
description: Plans a non-trivial change before any code and waits for approval. Never implements.
---

# Workflow: plan-feature

Input: the requested feature or change (`$ARGUMENTS` if the tool provides it). Triggered by "plan mode", "make a plan" (in any language) or this command.

Use it when the change touches more than two files or brings a new contract, a database change, an integration, or a new or materially changed screen. A typo, a one-line fix, a rename or a copy change that follows an obvious pattern is done directly.

Do not implement. Wait for explicit approval before any code change. Follows [`working-rules`](../../references/shared/working-rules.md) and [`writing`](../../references/shared/writing.md).

## Steps

1. **Understand.** Restate the request as a product sentence. Note what is out of scope and what must keep working. Do not propose a solution yet.
2. **Alternatives.** Only when a product or data-model choice is open. Show the options, recommend one and go with it unless the user says otherwise. When the choice needs outside evidence, run the [`benchmark`](../../agents/shared/benchmark.md) agent.
3. **Sweep.** Find the files the change touches and the existing module or feature with the same shape. Keep the file list; do not paste contents.
4. **Plan.** Run the [`planner`](../../agents/shared/planner.md) agent once, with the request, the decision taken, the sweep result and the section list below. Parallelize only independent reads.
5. **Specialists.** When a table is created or altered, review the schema. When a screen is in scope, get the visual brief and its states. Fold blocking findings into the plan before showing it.
6. **Check** the plan against the quality gate.
7. **Deliver.** Save it, send the chat summary and wait. A question is answered without changing the plan ([`working-rules`](../../references/shared/working-rules.md#for-the-main-agent)).

## Where the plan lives

The folder `plans/<topic>/` (kebab-case, in English), never in the project root and never as a loose file in `plans/`. Files are numbered in reading order:

```text
plans/<topic>/
  00-index.md               entry point, template below
  01-diagnosis.md           what the code does today and what motivates each change
  02-architecture.md        contexts, dependency direction, boundaries, patterns
  03-<context>.md           one file per context or module, in dependency order
  ...
  NN-database.md            tables created, changed, renamed and removed, per migration
  NN-transactions-tests.md  transactions, concurrency, idempotency, tests, acceptance criteria
  NN-permissions.md         permissions and permission per endpoint or screen
  NN-contracts.md           complete request and response contracts
  NN-phases.md              phases and tasks that can be delegated, with owners and verification
```

Keep only the files that apply. A small plan has the index and two or three files. Each context file follows the plan sections below. A plan that is redesigned keeps the previous version in `_v1/` inside the same folder.

### `00-index.md`

```markdown
# <Name> plan

<What is redesigned or built, in two or three sentences, and the constraints that change the design (for example: nothing is in production, so no backward compatibility).>

Source of truth: the code read on <date> at <paths>. <What was not used as a source.> Where this plan says "today", it is what the code does.

## How to read

| File | Content |
|---|---|
| [01-diagnosis.md](01-diagnosis.md) | ... |

## Closed decisions

Whoever implements does not decide architecture. These apply to every task.

| # | Decision | Reason |
|---|---|---|
| D1 | ... | ... |

## Conventions that do not change

<Project rules that keep applying, with a link to where they live.>

## Deferred items (recorded, not in any phase)

| Item | Where it fits when it comes in |
|---|---|
```

Decisions are numbered once (`D1`, `D2`, ...) and the other files cite the number instead of discussing them again.

The plan and the summary are delivered in the user's language. Translate headings and file names too. Keep paths and symbols as they are in the repository.

## Plan sections

In this order. If one does not apply, say so in one sentence and why.

1. **Problem**: one product sentence, expected behavior, out of scope, what does not change. State the cause found in this codebase, not the request restated as a diagnosis.
2. **Alternatives**: options, cost of each and recommendation. Sources when there was a benchmark.
3. **Reference pattern**: what already exists and will be copied, with paths, and what differs.
4. **Code read**: files by layer; business rules with file and line. A rule seen only in a document is marked unverified. Then the current execution flow from entry to persistence or screen to API; one diagram when there is a decision point.
5. **File tree**: complete, each node marked `[NEW]`, `[CHANGE: what]` or `[REMOVE]`. Never "and N more files", tests included.
6. **Where each thing lives**: layer and component by responsibility, whether each one changes, permissions, architecture risks.
7. **Data**: tables, columns, keys, indexes, migration, and what happens to existing rows.
8. **Contract**: each endpoint with method, route, permission and complete, indented JSON for request, response and every error. A contract that could not be confirmed is marked so; never invent a payload.
9. **Classes**: table of new, changed and removed (classes, components, hooks or modules).
10. **Waves**: each task with owner, side (back or front), files (no overlap inside a wave), expected change and done criterion; dependencies between waves.
11. **Tests**: scenarios by layer, named as condition and expected behavior. Say which run and how.
12. **Postponed**: everything left for later, and known risks that stay.
13. **Record**: is a spec needed? an ADR? One sentence each. Write them only if asked.

Then one sentence: the product decision still open, or that none remains.

The last line of every plan names who does what, with the models set in the agent files: `Models: planning <model>, implementation <model>, search <model>`. Approving the plan approves them.

## Screen items

Add these for every screen the plan creates or changes:

- **User and moment**: who is on the screen, what they are doing and what they need to decide or finish.
- **Hierarchy**: reading order, focal point and primary action.
- **States**: loading, empty, no results, error, success, partial, disabled and no permission. Say what each one shows.
- **Narrow screen**: what reflows, collapses or moves.
- **Invariants**: behavior the screen has today that must survive the change.
- **Reuse**: existing components and variants to use.
- **Rendered validation**: route, viewport sizes, data and states to force, and before and after evidence for an existing screen. Code that compiles does not prove the screen is right.

Replace adjectives such as "modern" or "clean" with decisions.

## Writing a good task

| Vague | Executable |
|-------|-----------|
| "Fix the screen" | "In the list screen, show the empty state when the filtered result is zero; keep the search text" |
| "Add tests" | "When the reason is empty then the request returns 400, in the service test" |
| "Adjust the service" | "Add `cancel(orderId, reason)` `[NEW]`, copying the shape of the existing state change" |

Each task names objective, owner, files, expected change, dependencies and done criterion. Order by dependency: data and rule first, then access and contract, then consumers and screen.

## Chat summary

Up to 15 lines, plain language:

```text
Plan: <file>
What changes: <2 to 3 lines>
Pattern copied: <module or feature>
Waves: <N>, one line each
Needs your decision: <items, or "nothing">
Models: planning <model>, implementation <model>, search <model>
```

## Quality gate

Reread the whole `AGENTS.md` and check the plan against it, without waiting for the user to ask. Then confirm:

- [ ] Every file and symbol cited exists, or is marked new.
- [ ] The tree lists every touched file on its own line.
- [ ] JSON is complete and indented.
- [ ] Every task has files and a done criterion; no two tasks in a wave share a file.
- [ ] A competent engineer could execute it without guessing a product, architecture or design decision.
- [ ] Deferred items are listed.
- [ ] Nothing was added that nobody asked for.

## Common mistakes

| Mistake | Instead |
|---------|---------|
| Designing before reading the code | sweep first |
| Planning from documentation | confirm each rule in code and tests |
| A new abstraction next to an existing one | copy the reference pattern |
| Asking what the repository can answer | read it |
| A catalog of options with no recommendation | choose and say why |
| Editing the plan because of a question | answer the question |
