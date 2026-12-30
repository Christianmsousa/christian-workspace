# API contract

What an endpoint promises to its consumers. Read when creating or changing a route, payload or listing.

## Choices the project declares in `AGENTS.md`

| Choice | Options |
|--------|---------|
| Casing of JSON, query parameters and business headers | one convention for the whole API |
| Backward compatibility | additive changes only, with versioning or deprecation; or breaking changes allowed with no shim |
| Route prefix and versioning | e.g. `/api/v1`, or unversioned |
| Scope parameters | which narrower scopes exist below the tenant |

Do not assume any of them. Read `AGENTS.md`, then a neighbouring controller.

## Routes

- Nouns, plural: `/orders`, `/orders/{order_id}/lines`.
- Field and route names a user of the product recognizes, not internal mechanism names.
- The back-end owns route names; a name suggested by a consumer is input.
- An action that is not CRUD is a sub-resource (`POST /orders/{order_id}/cancellations`), not a verb bolted onto an update.
- A path variable only where the resource is owned by it. An optional filter is a query parameter.

## Payloads

- One request and one response type per endpoint, never shared, even when the fields match today. Sharing couples two contracts that will change for different reasons.
- The transport type is neither the domain type nor the persistence entity. The response is built from a result of `core` through a factory (`from(...)`) or mapper.
- Declare the JSON naming strategy on the type, or once for the application.
- Choose and keep one rule for absent values: omit nulls, or always send the key. Contracts that clients compare (histories, events) keep every key present.
- A sensitive field the caller may not see is omitted by the server, not hidden by the client.
- Identifiers are opaque strings. Instants carry an offset (ISO 8601). Money follows one representation.

## Query parameters and scope

- Name every parameter explicitly; never inherit the variable name.
- Optional narrower scope is an optional query parameter. Present means that scope; absent means the whole tenant, limited by the caller's permissions.
- When two scopes can be sent, write the precedence: most specific wins (`warehouse_id` over `branch_id` over tenant).
- Never carry scope in an ad hoc header: it is invisible in logs, links and docs.

## Listing

- One page envelope for the whole API; never create a second page class.
- Cursor pagination for data that grows or changes while being read.

```json
{
  "items": [],
  "has_next": true,
  "next_cursor": "opaque-value"
}
```

| Rule | Value |
|------|-------|
| Parameters | `next_cursor` (opaque), `page_size` (default and maximum declared, e.g. 20 and 100) |
| Order | total: the sort key ends in a unique column (`created_at DESC, id DESC`) |
| Invalid cursor | client error, never an empty page |
| Partial content | if the project uses 206 while there is a next page, every listing does |

Build the cursor predicate only when a cursor was sent. A first page has none, and comparing with null returns no rows.

```sql
-- first page
SELECT id, created_at, status
FROM orders
WHERE company_id = :company_id
ORDER BY created_at DESC, id DESC
LIMIT :page_size + 1;

-- following pages
SELECT id, created_at, status
FROM orders
WHERE company_id = :company_id
  AND (created_at, id) < (:after_created_at, :after_id)
ORDER BY created_at DESC, id DESC
LIMIT :page_size + 1;
```

Read one extra row to fill `has_next` without a count.

## Status codes

| Case | Status |
|------|--------|
| Created | 201, or 200 if the project does so everywhere |
| Invalid body, or a reference in the body that does not exist | 400 |
| Missing or invalid credentials | 401 |
| Authenticated but not allowed, including wrong scope | 403 |
| Resource in the path does not exist | 404 |
| State or version conflict, duplicate | 409 |
| Well-formed but refused by a business rule | only where the project already uses 422 |
| An external dependency failed (partner 5xx, timeout, connection) | 424, never 500 |
| Bug of ours | 500 |

Some projects answer 404 for another tenant's resource so its existence is not revealed. Declare which and be consistent. Error body: [`authorization-and-errors`](authorization-and-errors.md).

## Writes that may repeat

A command with a side effect that a client may retry (payment, stock movement, external call) takes an idempotency key.

| Request | Result |
|---------|--------|
| New key | executes and stores key, payload fingerprint and result |
| Same key, same payload | returns the stored result, applies nothing |
| Same key, different payload | 409 |

The key is stored in the same transaction as the effect, under a unique constraint.

## Concurrent edits

A resource edited by several people carries a `version`. The write sends the version it read; a stale one answers 409 and the client reloads.

## Documenting an endpoint

State it completely, in plans and in the API description:

```text
POST /api/v1/companies/{company_id}/orders/{order_id}/cancellations
Permission: ORDER_CANCEL
Scope: branch_id optional; absent = company-wide
```

```json
{
  "reason": "CUSTOMER_REQUEST",
  "version": 3
}
```

```json
{
  "id": "0190a3c2-7b1e-7c41-9a55-2f8a1d0c9e11",
  "status": "CANCELLED",
  "version": 4
}
```

```json
{
  "code": "ORDER_ALREADY_SHIPPED",
  "description": "Order was already shipped"
}
```

List every error. JSON format: [`writing`](../shared/writing.md#everything).

## Keeping it true

Every new or changed endpoint updates the project's API description or request collection in the same change (skill [`sync-api-collection`](../../skills/back/sync-api-collection/SKILL.md)). When a doc and the code disagree, the code wins and the divergence is reported.

## Checklist

- [ ] Route named for the product, following neighbours
- [ ] Own request and response types
- [ ] Parameters named in the declared casing
- [ ] Permission and scope declared
- [ ] Every error has a status, a code and a test
- [ ] Listing uses the single envelope and a total order
- [ ] Retried side effects are idempotent
- [ ] API description updated

## Common mistakes

| Mistake | Fix |
|---------|-----|
| Returning the persistence entity | build a response type |
| Reusing the create request for update | separate types |
| `userId` query parameter in a snake_case API | name it explicitly; add an architecture test |
| Tenant id read from the body | take it from the verified session |
| 500 for a missing body reference | 400 with a code |
| Offset pagination over a fast-growing table | cursor |
