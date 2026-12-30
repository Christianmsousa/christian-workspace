# Writing standard: plans, answers and documents

## Language

- Guides in `.ia/` are written in English.
- Chat replies and delivered plans follow the user's language.
- Paths and symbols appear as they are in the repository.

## Everything

- No emojis in plans, docs, PRs, comments or answers.
- Direct. Explain why, not only what.
- Use the product's vocabulary, not internal mechanism names.
- Technical and natural tone, as when explaining to an experienced colleague: not telegraphic, not ornate, no marketing.
- Tables and code blocks only when they help understanding, never as decoration.
- JSON always complete and indented with 2 spaces, never on one line.
- Titles in sentence case, short and descriptive.

| Weak title | Better |
|------------|--------|
| Solution | Recalculating cost on each stock entry |
| Problem | Two requests reserve the same item |
| A Complete And Detailed Comparison Of The Options | REST or events for order updates |

## Chat

- Short, plain language, readable on a phone.
- Start with the answer or the result, not with what was done to get there.
- Do not assume the person read the plan; the detail stays in the file.
- A question is not an order to act: see [`working-rules`](working-rules.md#for-the-main-agent).
- Do the recommended thing; ask only when you cannot proceed without the answer.

## Plan

- Starts with the problem in one product sentence.
- Every claim about the code cites file and line. What came only from a document is marked unverified.
- No "and a few more files", "the others only change X" or wildcards: list one per line.
- One recommendation, not a catalog of options. If there is a choice, say which and why.
- Everything postponed appears in a list. Nothing disappears silently.
- No design decision is left for the implementer to guess.

## Technical explanations and articles

For architecture, decision records, onboarding and product engineering texts.

**Order**: context and reader, problem, decisions, architecture, practical example, what was learned. Say why before how.

**Prose first.** Explain flows, decisions and trade-offs in paragraphs that connect the ideas. Lists are for small sets of examples, parameters or alternatives; after a list, return to prose. A column of fragments hides the reasoning.

**Tell how the decision happened**: where the limitation appeared, which hypotheses were considered, what each would cost and why this one won. Show good and bad consequences for users, the team and future integrations.

**Make it concrete.** Prefer an everyday operation with data before and after to an abstract description. For an API, show request, success and error responses, and which other flows the call affects (queues, caches, audit, billing). For relationships, a small text diagram is enough:

```text
orders
  |--< order_items >--| products
```

**Sequence diagrams** (Mermaid) when several components take part, work is asynchronous or order matters. Keep to about 12 messages, split otherwise; use `alt` for the error path; introduce the scenario before the diagram and say afterwards what it reveals.

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Database
    Client->>API: POST /orders
    API->>Database: insert order and reserve stock
    alt no stock
        API-->>Client: 409 Conflict
    else reserved
        API-->>Client: 201 Created
    end
```

**Close each large section** with its trade-off, limitation or lesson. State known gaps and the planned fix.

**Cite** the standard, RFC or reference that justifies a choice. Paraphrase; do not copy long passages.

## Status during execution

Per wave, a few lines: what finished, what failed (with the output), what comes next.

## Honesty

- If it did not run, say so. If a test failed, show it.
- Separate what was observed from what was inferred.
- "Done" only after checking.

## Before sending

- [ ] Would someone who was not in the conversation understand it?
- [ ] Is the first sentence the answer or the problem?
- [ ] Can any paragraph, table or list be removed without loss?
- [ ] Is every cited name real?
