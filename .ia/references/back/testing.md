# Back-end testing

Which layer to test at, how to name, and how to keep the suite fast.

## Choose the layer

| Need | Layer |
|------|-------|
| Behavior of one class: rule, mapping, branch | unit test, no framework context (default) |
| Transaction, query, constraint, lock, serialization, security filter | integration test |
| Executable example for people | request collection, not a test |

State the choice in one sentence. Pick the cheapest layer that can actually fail for the risk: a mocked repository cannot prove a query filters by tenant.

| Database behavior | Where |
|-------------------|-------|
| Simple mapping and service wiring | in-memory database, if the project uses one |
| Constraints, native SQL, locks, concurrency, migrations | real engine in a container |

## Framework contexts

Starting the application is usually the main cost of the suite. Each distinct combination of mocks, properties or imports starts another one and keeps it in memory.

1. No context: the default.
2. An existing base class: extend it and declare no context annotation in the test class.
3. A new context: only when no base fits; record the reason in a guard list and get approval.

- A mock enters a shared base only when every class of the base already mocks it, or it is an outgoing call none exercises; otherwise a class silently gets `null`.
- Use the inherited mock field; declaring it again changes the context.
- Never change an assertion to make a class fit a base.
- A slice context is one more context, not a cheaper one.
- Keep a table in the project of the bases and when to use each, and a guard test against context annotations outside them.

## Data isolation

- Each test owns its data: random tenant id, its own records.
- Never rely on rows left by another class. A global table (outbox) is cleared before counting on it.
- Time is injected or passed in when it is the rule under test.
- Lower the password hashing cost in the test profile.

## Naming

One convention for the whole project. Without one:

```java
@Nested
@DisplayName("When the order is already shipped")
class WhenOrderIsShipped {

    @Test
    @DisplayName("When cancelling then reject with conflict")
    void whenCancellingThenRejectWithConflict() { }
}
```

- `when<Condition>Then<Outcome>`; the name states condition and result, not the subject alone.
- Nest only when three or more tests share the same condition.
- When the existing suite is mixed, new tests follow the standard; rename old ones only after reading what each really asserts. A wrong name is worse than an old one.

## Structure

```java
// arrange
var order = OrderFixtures.shipped(companyId);
when(gateway.findByIdAndCompanyId(order.getId(), companyId)).thenReturn(Optional.of(order));

// act and assert
assertThatThrownBy(() -> service.cancel(order.getId(), companyId))
    .isInstanceOf(OrderAlreadyShippedException.class);
verify(gateway, never()).save(any());
```

- One behavior per test.
- Assert the outcome and the absence of effects on rejection.
- Verify interactions only when the interaction is the behavior.
- Extend an existing fixture or factory before creating one.

## What to cover

| Change | Cases |
|--------|-------|
| New rule | accept, reject, boundary |
| New endpoint | success, validation, denied, other tenant, not found |
| Write with retry | replay same key, same key other payload |
| Concurrent edit | stale version |
| History | entry written, old value preserved, rollback on failure |
| Query | filters, order, cursor, tenant |
| Bug fix | a test that fails without the fix |

## Left out of coverage

The Feign `ErrorDecoder` and the integration exception classes get no tests and are excluded from the quality gate:

```properties
sonar.coverage.exclusions=**/dataprovider/integration/**/exception/**,**/common/exception/Integration*
```

```xml
<configuration>
  <excludes>
    <exclude>**/dataprovider/integration/**/exception/**</exclude>
    <exclude>**/common/exception/Integration*</exclude>
  </excludes>
</configuration>
```

## Running

| Moment | Run |
|--------|-----|
| While working | the class you changed |
| End of a task | the module |
| End of a wave | architecture tests |
| End of a feature, once | full suite |

One test process at a time, with a memory limit. Commands: [`java-spring`](../../stacks/java-spring.md).

## Output

```text
Layer: <unit | integration>, because <one sentence>
Extended: <base, fixture or factory>
Scenarios: <list>
Result: <passed | failed with output | not run, why>
```

## Refuse

Production code changed to satisfy a test without saying so; assertions weakened; `sleep` as synchronization; tests that depend on order; a new context or container without need; calls to real partners.
