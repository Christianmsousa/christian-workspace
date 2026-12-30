---
description: Executes an approved plan in waves, with a check and a review after each wave.
---

# Workflow: implement-feature

Input: the plan approved in [`plan-feature`](plan-feature.md) (`$ARGUMENTS` if the tool provides it). Triggered by an explicit approval such as "go ahead" or "approved", or this command.

Gate: a non-trivial change needs an approved plan. A task of up to two files with no design decision is done directly, without this workflow. The main agent coordinates and does not implement the waves. Follows [`working-rules`](../../references/shared/working-rules.md).

## Before the first wave

1. Read the plan file again; it may have changed after approval.
2. Check the working tree (`git status`). Uncommitted work by someone else is not overwritten or reverted.
3. Confirm the files of each wave do not overlap.

## Pick the side of each task

| Task | Agent | Workflow |
|------|-------|----------|
| Back | [`implementer-back`](../../agents/back/implementer-back.md) | [`implement-back`](../back/implement-back.md) |
| Front | [`implementer-front`](../../agents/front/implementer-front.md) | [`implement-front`](../front/implement-front.md) |

A task that spans both sides is split in two. When the front depends on a new contract, the back wave goes first or the contract is fixed in the plan.

## Per wave

1. **Launch** one implementer per task, in parallel only when the files are disjoint. When in doubt, run in sequence.
2. **Wait** for all of them. Do not read, edit or delete their files before that.
3. **Check once**: the project's quick check (build, type check or architecture tests). A failure goes back, with the output, to the owner of the file, so it keeps its context. After three rounds, stop and report.
4. **Review** with the [`code-reviewer`](../../agents/shared/code-reviewer.md). Blocking findings go back to the file owner; run step 3 once after the fixes.
5. **Status** to the user.

### Brief for an implementer

```text
Task: <number and name, from the plan file and section>
Files you own: <list; do not edit others>
Copy the pattern of: <paths>
Expected change: <what>
Done when: <criterion>
Report: files changed, what you verified, what you did not
```

Point to the plan section and the files; do not paste whole documents.

### Status

Short enough to read on a phone:

```text
Wave 2 of 4: <theme>
Done: <what finished>
Running: <what is in progress>
Failed: <what, with the output, or nothing>
Left: <what remains>
```

## When the plan is wrong

If the code contradicts the plan (a symbol that does not exist, a rule that was missed), stop that task and say so. A small correction that keeps the design is made and reported. A change of contract, data model or scope goes back to the user with a recommendation.

A finding outside the scope becomes a list item, not new work.

## At the end

1. The full suite once. Failures go back to the owning agent.
2. For screens, the rendered validation the plan described. If it was not done, say the visual check is pending.
3. Final report: what changed, what was verified, what was not, what was left for later, manual steps (migration, environment variable, deploy order).
4. Summary in the plan file, so a new session can start from it.
5. Five lines on what needed rework and why. Offer [`memory-promotion`](memory-promotion.md) only for a lesson that cannot be derived from the code.

No docs, ADRs or specs unless the plan asked for them.
