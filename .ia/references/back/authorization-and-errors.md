# Authorization and errors

Read when exposing a route, restricting an action or data, or raising an error.

## Three questions, three owners

| Question | Who answers |
|----------|-------------|
| Who is calling, is the session valid | authentication |
| May this account do this kind of action | the module that owns the person (roles, permissions) |
| May they do it to this object | the module that owns the data (tenant, scope, ownership) |

Passing the first two does not answer the third. A permission check without an object check lets an id from another tenant through.

## Declaring access

- Every endpoint declares what it requires, on the method.
- State the meaning of a list: is `{A, B}` any of them or all of them. Read the annotation or middleware, do not guess.
- A declaration with no permission authenticates only. If the path carries a tenant id, check membership explicitly.
- Public and machine routes (webhooks, internal key, public token) are an explicit list with a reason each, and a test fails when a route is neither protected nor listed.
- If there is a super-role that bypasses permissions, write down every rule it does not bypass.

```java
@PostMapping("/{order_id}/cancellations")
@Auth({Permission.ORDER_CANCEL})
public ResponseEntity<CancelOrderResponse> cancel(...) { ... }
```

## Permission naming

| Pattern | Use |
|---------|-----|
| `<SUBJECT>_VIEW`, `<SUBJECT>_WRITE`, `<SUBJECT>_DELETE` | basic access |
| `<SUBJECT>_<ACTION>` | sensitive action with its own grant (`ORDER_CANCEL`, `ORDER_DISCOUNT`) |
| `_SCOPE` and `_TENANT` suffixes | act only on assigned units, or on any unit of the tenant |

The enum in code is the canonical list. Docs record the rules and the grouping, not a copy.

## Where the logic lives

One named method on the authorization component, never inline in a controller:

```java
public void requireOrderAccess(String userId, String companyId, Order order) {
    if (!order.belongsTo(companyId)) {
        throw new OrderNotFoundException(order.getId());
    }
    if (!canActOnBranch(userId, order.getBranchId())) {
        throw new BranchAccessDeniedException(order.getBranchId());
    }
}
```

A listing has no object to check, so the same component gives the scope to filter by, `allowedBranchIds(userId, companyId, branchId)`: the requested branch after checking it, or every branch the caller may act on when none is sent.

## Flows that consult other data

The write permission of a flow includes read-only access to what the flow consults (creating an order reads products and customers). Add the flow's permission to each consulting route and keep a test that fails when one is missing. The read permission of a flow never opens the registers behind it.

## Field visibility

- Decided on the server, with one predicate (`canSeeCostPrice`).
- The response omits the field.
- Apply it everywhere the value can leak: detail, listing, summary, export, history metadata.
- Hiding a button is convenience, not control.

## Errors

| Kind | Examples | Type | Status |
|------|----------|------|--------|
| Business or caller error | not found, not allowed, wrong state | dedicated exception of the module with a stable code | 4xx |
| Broken invariant or wiring | unreadable stored data, missing handler | separate technical exception of the module | 500 |
| Partner failure | timeout, 4xx or 5xx from an API | gateway exception, see [`new-feign-integration`](../../skills/back/new-feign-integration/SKILL.md) | mapped |

**Generic exceptions are forbidden.** Never throw the language's own exceptions (`IllegalArgumentException`, `IllegalStateException`, `RuntimeException`, bare `Exception`): every error the project raises is an exception of the project. It has no exception for this case yet? Create it in the module, extending `ApiException`.

Each exception carries the API's error body (`ApiError`): status, `code`, `description` and, for field problems, `errors`. The caller reads the same shape for every failure.

```java
public class OrderAlreadyShippedException extends OrderException {
    public OrderAlreadyShippedException(String orderId) {
        super(ApiError.createApiError("Order was already shipped", 409, "ORDER_ALREADY_SHIPPED"));
    }
}
```

- Every exception of ours extends `ApiException`, so one handler covers them all.
- One error body shape for the whole API; the client relies on the code, never on the message.

```json
{
  "code": "ORDER_ALREADY_SHIPPED",
  "description": "Order was already shipped"
}
```

## Handling

| Do | Do not |
|----|--------|
| Catch to add context, translate, or recover in a defined way | swallow (`catch (Exception ignored)`) |
| Let the transaction roll back | catch inside the transaction and continue |
| Keep the cause when rethrowing | replace it and lose the stack |
| Log once, where it is handled | log and rethrow at every layer |

## What never leaves

No stack trace, query, internal class name or secret in a response. No password, token, card data or full personal data in logs. Partner messages are sanitized and cut before being stored or logged.

## Sessions

When the project uses cookie sessions, check: `HttpOnly`, `Secure`, `SameSite`; an origin check on state-changing calls; the token never in the response body; the renewal token replaced on use; lockout on repeated failures. Deadlines read an injected clock so tests can move time.

## Tests

For each protected route:

| Case | Expected |
|------|----------|
| Allowed permission | success |
| No permission | 403 |
| Permission, wrong unit | 403 |
| Another tenant's resource | 404 or 403, per project rule |
| No session | 401 |

For each error a change can raise: status and code. An expected 4xx is a passing test.

## Common mistakes

| Mistake | Fix |
|---------|-----|
| `findById` without tenant filter | `findByIdAndCompanyId` |
| Permission `if` in the controller | named method on the authorization component |
| Listing filtered, detail route not | same scope rule on both |
| Restricted field blanked but still in exports | one predicate applied to all outputs |
| New route with no declaration | route-coverage test |
