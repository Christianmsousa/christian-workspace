# Timeline tables

The history a user reads on a record ("who did what, when"). Read when creating or changing any `*_timeline` table, its metadata or its endpoint.

## Is it a timeline

| Need | Use |
|------|-----|
| The user sees events of one record | timeline |
| Technical trace, idempotency, correlation | engine or application log |
| Rebuild a balance | ledger |
| Past values used by calculations | validity period |

Do not serve one purpose with another's table: a technical log exposes internal names and changes shape freely.

## Ownership

- Each module owns its `<subject>_timeline`, its service and its endpoint.
- No central table and no `timelines` module: a central one forces every module to share a shape and couples their releases.
- Only the actor vocabulary is shared (`USER`, `SYSTEM`, and the project's other origins). Which origins a module accepts is its own rule.

## Table

```sql
CREATE TABLE order_timeline (
    id               VARCHAR(36)  PRIMARY KEY,
    company_id       VARCHAR(36)  NOT NULL,
    order_id         VARCHAR(36)  NOT NULL,
    entry_type       VARCHAR(60)  NOT NULL,
    schema_version   INTEGER      NOT NULL DEFAULT 1,
    actor_origin     VARCHAR(20)  NOT NULL,
    actor_id         VARCHAR(36),
    actor_name       VARCHAR(255),
    initiator_origin VARCHAR(20),
    initiator_id     VARCHAR(36),
    initiator_name   VARCHAR(255),
    occurred_at      TIMESTAMPTZ  NOT NULL,
    metadata         JSONB        NOT NULL,
    CONSTRAINT ck_order_timeline_schema_version CHECK (schema_version >= 1),
    CONSTRAINT ck_order_timeline_metadata CHECK (jsonb_typeof(metadata) = 'object'),
    CONSTRAINT fk_order_timeline_order
        FOREIGN KEY (company_id, order_id) REFERENCES orders (company_id, id)
);

CREATE INDEX idx_order_timeline_cursor
    ON order_timeline (company_id, order_id, occurred_at DESC, id DESC);
```

- Insert-only: no `updated_at`, no rendered `description`. `occurred_at` is the time of the fact.
- The foreign key has no `ON DELETE`: history is not erased by deleting the subject.
- Origins are not checked by the database; the service enforces the actor rule.

## Actor and initiator

| Who performed | `actor` | `initiator` |
|---------------|---------|-------------|
| A person | `{origin, id, name}` | `null` |
| The system, triggered by someone | `{SYSTEM, null, null}` | `{origin, id, name}` of who caused it |
| The system, on its own (schedule) | `{SYSTEM, null, null}` | `null` |

An initiator always has an id and is never `SYSTEM`. The name is copied at write time, so a later rename does not rewrite history. Put this in one private `actorOf(...)` of the timeline service and test it.

## Metadata

One top-level class per entry type, implementing a marker interface of the module. No free map, no nested class. A repeated block becomes its own class.

```java
@Getter @Builder @NoArgsConstructor @AllArgsConstructor
@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public class OrderCancelledMetadata implements OrderTimelineMetadata {
    public static final int SCHEMA_VERSION = 1;
    private String reason;
    private BigDecimal refundedAmount;
}
```

The entry type enum holds its metadata class, so the reader deserializes by it:

```java
@Getter
@RequiredArgsConstructor
public enum OrderTimelineEntryType {
    CREATED("Order created", OrderCreatedMetadata.class),
    CANCELLED("Order cancelled", OrderCancelledMetadata.class);

    private final String description;
    private final Class<? extends OrderTimelineMetadata> metadataType;
}
```

- Unreadable stored JSON is a technical exception (500), never a silently skipped entry.
- A field restricted by permission is removed on read.
- Never: card data, secrets, raw partner payloads or messages, or sentences built by the server. The client writes the text from type and metadata.

## Writing

- One typed public method per event: `created(...)`, `cancelled(...)`. No generic `record(type, map)`.
- Joins the caller's transaction (`REQUIRED`). If the history write fails, the change fails; never catch it away.
- Only events the user cares about. An action with no visible change records nothing.
- Retries and replays must not duplicate entries: write it inside the idempotent section.

```java
@Transactional(propagation = Propagation.REQUIRED)
public void cancelled(Order order, Actor actor, String reason) {
    append(order, CANCELLED, actor, OrderCancelledMetadata.builder().reason(reason).build());
}
```

## Versioning

| Change | Action |
|--------|--------|
| Optional field added | same version |
| Field renamed or restructured | same `entry_type`, raise `schema_version` |
| New meaning | new `entry_type` |

From the first version 2 on, the back-end converts old versions to the current one before answering (one upcaster per class). Keep one contract fixture per type and version; the round-trip test fails on a rename without a version bump.

## Endpoint

`GET .../orders/{order_id}/timeline`, with the read permission of the subject. Item keys are always present:

```json
{
  "id": "0190a3c2-7b1e-7c41-9a55-2f8a1d0c9e11",
  "entry_type": "CANCELLED",
  "schema_version": 1,
  "actor": {
    "origin": "SYSTEM",
    "id": null,
    "name": null
  },
  "initiator": {
    "origin": "USER",
    "id": "0190a3b0-1111-7222-8333-444455556666",
    "name": "Sample User"
  },
  "occurred_at": "2026-01-15T15:35:25.469534Z",
  "metadata": {
    "reason": "CUSTOMER_REQUEST"
  }
}
```

| Parameter | Meaning |
|-----------|---------|
| `entry_type` | list, optional |
| `actor_id` | optional |
| `occurred_from`, `occurred_to` | ISO 8601 with offset, optional |
| `next_cursor`, `page_size` | per [`api-contract`](api-contract.md) |

Order `occurred_at DESC, id DESC`. No free-text search. In the API description, list the metadata shapes as alternatives (`oneOf`).

## Tests

- Each write method: entry type, actor rule, metadata values.
- System actor has no id or name; initiator has an id.
- A failing history write rolls the change back.
- Fixture round-trip per entry type and version.
- Endpoint: filters, cursor, another tenant, restricted fields.

## Enforce

Architecture or schema tests for: required columns and constraints, the cursor index, no map in metadata, one metadata class per type.
