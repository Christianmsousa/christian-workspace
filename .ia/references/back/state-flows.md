# State flows and step chains

For a record whose status changes through events with guards and side effects. Below that size, a method on the entity is enough.

## When to adopt

| Sign | Simple method | Declared flow |
|------|---------------|---------------|
| Statuses | 2 to 3 | 4 or more |
| Events per status | one | several |
| Guards per event | one or two | several, reused |
| Side effects | one write | several, ordered |
| Variants of the same process | none | several types sharing steps |

Adopting it is a design decision: record it, and do not introduce a flow engine for one `if`.

## Parts

| Part | Does | Returns |
|------|------|---------|
| Flow definition | which events each status accepts and where they lead | the graph |
| Rule | checks a precondition, changes nothing | success or rejection |
| Validator | reusable check behind one or more rules | outcome with error or values to publish |
| Command | performs one effect | success or rejection |
| Engine | runs rules then commands, records, applies the transition | result of the event |

## Definition

Group by status, not by event, so one block answers "what can happen now".

The block below is pseudocode: `whenIn` and its chain are not a library. Write the definition in whatever the project has, or a small builder of its own, with these properties.

```text
.whenIn(DRAFT)
    .on(UPDATED).staysHere()
        .command(UPDATE_HEADER)
    .on(SUBMITTED).to(PENDING_APPROVAL).primary()
        .rule(VALIDATE_LINES)
        .command(FREEZE_PRICES)

.whenIn(PENDING_APPROVAL)
    .on(APPROVED).to(COMPLETED).primary()
        .command(APPLY_APPROVAL)
```

- One block per status; each event declared once.
- The event header keeps origin and destination on one line. `staysHere()` marks a repeatable event, which is how a status waits.
- `primary()` marks the event a caller is expected to send to move forward; the "next action" is derived from it, never declared twice.
- One step per line.

## Steps

- Return a result object; do not build errors ad hoc inside the step.
- Error codes are constants at the top of the class.
- A rejection carries code, message, exception (none for a plain validation) and the name of the step, so logs show where it stopped.
- Rules run before any command. Commands run in order, inside one transaction, or each declares how it is compensated.

```java
@Override
public StepResult execute(FlowContext context) {
    var outcome = validator.validate(context);
    if (outcome.hasError()) {
        return StepResult.reject(REJECTED, outcome.message(), null, SOURCE);
    }
    outcome.publishTo(context);
    return StepResult.success();
}
```

## Events

- An event carries an idempotency key and the version the caller read.
- Persist the event with its processing status (`PENDING`, `PROCESSING`, `DONE`, `REJECTED`); after a finished flow none stays pending.
- Cancel and reverse are events with their own rules, not a status overwrite.
- User-visible events also write the [timeline](history-timeline.md).

## Tests

- The definition: every status reachable, every non-final status has a way out, no duplicate event.
- Each rule: accept and reject.
- Each flow: happy path, one invalid transition, stale version, replayed key.
