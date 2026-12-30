---
name: write-tests
description: Write tests for a front-end hook, component, utility or schema following the project's conventions and behavior-first rules. Use when asked for tests of front-end files or when new logic needs coverage.
---

# Write front-end tests

Rules and examples: [`testing`](../../../references/front/testing.md). Library setup: [`react-next`](../../../stacks/react-next.md).

## Flow

1. **Read** the whole target file and one existing test nearby.
2. **Map scenarios** before writing:

| Target | Scenarios |
|---|---|
| Hook | initial, loading, success, error, each handler, side effects (calls, invalidation, navigation), reset |
| Component | minimum props, optional props, each interaction, loading, empty, error, permission |
| Utility or mapper | normal input, edges, expected failures, every branch |
| Schema | valid case, each rule, cross-field rules, step subsets |

3. **Identify mocks** from the imports: app context, HTTP or service, router, toast, clock, storage. Mock only the boundary.
4. **Write** in `__tests__/`, names `When [condition] then [behavior]`, arrange, act, assert.
5. **Run** only these files.
6. **Prove they can fail**: break the behavior once, see red, restore.

## Do not

Change production code to make a test pass without saying so (a test that finds a bug is reported); add suppression comments; test the library; split one unit across many files.

## Report

Files written, scenarios covered, scenarios left out and why, output of the run.
