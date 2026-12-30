# Modules and layers

Where each thing lives in the back-end, and how to decide when it is not obvious. Holds for any language; folder names are examples and follow what the project already uses.

## Before creating anything

1. Find which module owns the subject (see [Ownership](#ownership)).
2. Find the closest thing that already exists in that module or a sibling: same kind of route, same kind of rule, same kind of query.
3. Copy its shape: folders, names, injection chain, payload style, tests.
4. Only then add what has no equivalent, and say so in the plan.

A new module is only justified after comparing it with an existing one, file by file. State the comparison.

## Shape of a module

```
<module>/
  entrypoint/              the module's door, see Entrypoint below
  core/
    domain/                entities, value objects, enums, invariants
    operation/             intent of an action: create, update, delete, query
    model/                 read results and command results, with methods on their own data
    service/               one domain
    usecase/               orchestrates several domains
    factory/               builds objects, no business rules
    exception/
  dataprovider/
    gateway/               interfaces for data access and partners
    persistence/           entities, repositories, implementations
    integration/           clients of external APIs
```

Flow: `controller -> usecase or service -> gateway -> repository`.

Dependencies point inward: `entrypoint` and `dataprovider` know `core`; `core` knows neither the transport nor the HTTP client, and reaches data only through gateway interfaces.

## How the folders talk

One request, from the door to the partner and back. Each arrow crosses with one type only.

```text
entrypoint/controller      HTTP request (payload/external)
   |  converts to
core/operation             what was asked: ChargeCreate, OrderCancelUpdate, OrderSearchQuery
   |
core/usecase or service    applies the rules on core/domain
   |  calls an interface, passing operation or domain
dataprovider/gateway       interface, speaks only core types
   |
dataprovider/persistence   maps to and from database entities
dataprovider/integration   maps to and from partner DTOs
   |  returns
core/domain or core/model  what comes back, ours
   |
entrypoint/controller      converts to the HTTP response (payload/external)
```

| From -> to | Crosses with | Never with |
|------------|--------------|------------|
| controller -> core | `operation/` | the HTTP request type |
| core -> data provider | operation or domain | a database entity or a partner DTO |
| data provider -> core | domain or `model/` | a database entity or a partner DTO |
| core -> controller | domain or `model/` | the response type built in the core |
| module -> module | `payload/internal` through the internal gateway | the other module's domain or service |

## Where does it go

| You are writing | Place | Not in |
|-----------------|-------|--------|
| Parsing, format validation, status code | controller and request type | service |
| "This can only happen if..." about one object | method on the domain entity or value object | service, controller |
| Load, call domain behavior, save, for one domain | service | controller |
| Coordinate two or more domains in one business action | use case | a service calling another module's data |
| A query or filter | data gateway implementation | service |
| What the caller asked for (filters, new values) | `operation/` | the HTTP request type passed inward |
| What is returned (summary, projection, command result) | `model/` | the persistence entity |
| Building an object with many parts | factory | factory that also decides business rules |
| Translating a partner response | gateway in `dataprovider` | core service |
| Deciding what a partner status means | core service | partner client |
| Scheduled or event-triggered work | `job/` or `listener/`, calling core | logic inside the job |

## Service or use case

| Situation | Use |
|-----------|-----|
| Reads or writes a single domain | service method |
| Needs data or effects from two or more domains | use case with one `execute` |
| Would only forward to one service | neither: the controller calls the service |
| The same orchestration is needed by HTTP and by a job | use case, called by both |

A use case reads as a script of named steps; each step is a private method with a verb name:

```java
public Order execute(OrderCreate operation) {
    var replayed = findPreviousAttempt(operation);
    if (replayed.isPresent()) {
        return replayed.get();
    }
    requireCustomerIsActive(operation);
    var order = openOrder(operation);
    reserveStock(order);
    return order;
}
```

Keep locks, transactions and external calls in a visible order. Group use cases in one folder per context, not loose in `usecase/`.

## Rules live in the domain

The entity or value object carries its invariants as methods; the service handles persistence and calls them.

```java
// Weak: the rule is in the service and can be skipped by the next caller.
if (order.getStatus() != OPEN && order.getStatus() != ON_HOLD) {
    throw new OrderNotEditableException(order.getId());
}
order.setNote(note);

// Better: the object protects itself.
order.changeNote(note);

public void changeNote(String note) {
    requireEditable();
    this.note = note;
}
```

A condition with more than two terms, or spread over more than one line, becomes a named method.

## Method names

A method name is a verb. The verb says what happens when the answer is "no".

| Verb | Meaning |
|------|---------|
| `require*` | throws a dedicated exception when the invariant does not hold |
| `validate*` | checks a whole request and throws on the first wrong field |
| `get*` | returns the thing; throws not found when it does not exist |
| `find*` | returns an optional |
| `list*`, `search*` | returns a collection or a page |
| `xOf` | builds a value from the arguments (`contextOf`) |

Avoid `check*`: it does not say whether it throws or answers. Do not set a flag inside an `if` only to read it later; return the boolean from a method.

One word per concept across the module. A variable is named after what it holds, and an injected dependency after its type in full.

## Enums

Every enum carries a description, and whatever else depends on the value lives in the enum, not in a `switch` elsewhere.

## Conversion and construction

- **No mapper class and no mapping library.** Conversion is a method of the type that knows both sides: the request converts itself (`toOperation`), the response builds itself (`from`), the persistence entity converts (`toDomain`), the partner request is built from the operation (`from`) and the partner response turns into our model (`toResult`). The gateway only calls.
- **Factory** when building an object needs several parts or a choice between shapes. It only builds; it decides no business rule.
- Chain of Responsibility, Template Method, Factory and Strategy, with examples: [design patterns](design-patterns.md).
- A validation that repeats becomes its own annotation: [custom annotations](custom-annotations.md).
- Properties and `application.yml`: [configuration](configuration.md).

## External partners

A partner is not a domain: nothing named after it goes in `core/domain`. The integration maps the partner to our own `core/model`, versioned by folder like the integration. Rule, tree and examples: [`new-feign-integration`](../../skills/back/new-feign-integration/SKILL.md).

## operation and model

`operation/` is what was asked. The first level is the verb of the action, and the class carries the matching suffix:

```
operation/
  create/     OrderCreate          new resource, submission, event to process
  update/     OrderCancelUpdate    mutation, cancel, reverse, resolve
  delete/     OrderDelete
  query/      OrderSearchQuery     filters and pagination, not returned data
```

- No HTTP verbs (`Get`, `Post`) and no vague suffixes (`Command`, `Criteria`, `View`, `Result`) inside `operation`.
- The result of a create, update or delete lives in `model/`, not in `operation/`.
- `model/` may have methods and rules about its own data; it imports no persistence entity, repository, query library or gateway implementation.
- A model that comes from a partner is versioned like the integration: `model/<capability>/v1/`, `v2/`.

## Entrypoint

Everything that starts work in a module enters here: HTTP, another module, an event or a schedule. What enters only converts and calls a service or use case. No rule, query or transaction, and no access to `dataprovider`.

```text
entrypoint/
  controller/                          OrderController
  payload/
    external/                          HTTP contract of this module
      request/<subject>/               CreateOrderRequest
      response/<subject>/              CreateOrderResponse
    internal/                          contract between modules
      request/                         OrderSearchInternalRequest
      response/                        OrderInternalResponse
      enums/                           OrderInternalStatus
  gateway/internal/                    OrderInternalGateway
    impl/                              OrderInternalGatewayImpl
  job/                                 ExpireOrdersJob
  listener/                            PaymentConfirmedListener
  publisher/                           OrderEventPublisher
```

| You have | Goes in | Never |
|----------|---------|-------|
| An HTTP route, including a partner webhook | `controller/` | in `core` |
| A scheduled task | `job/`, suffix `Job` | `@Scheduled` anywhere else |
| A reaction to an event | `listener/`, suffix `Listener` | logic inside the service that published it |
| Publishing an application event | `publisher/`, suffix `EventPublisher` | publishing from the controller |
| Something another module needs | `gateway/internal/` | importing the other module's `core` |

Create a folder only with its first class.

### DTOs: three families, never mixed

| Family | Lives in | Name | Seen by |
|--------|----------|------|---------|
| HTTP | `entrypoint/payload/external/{request,response}/<subject>/` | `<Action><Subject>Request`, `<Action><Subject>Response` | the API client |
| Between modules | `entrypoint/payload/internal/{request,response,enums}/` | `<Subject>InternalRequest`, `<Subject>InternalResponse`, `<Subject>Internal<Name>` | other modules |
| Partner | `dataprovider/integration/<partner>/<api>/<version>/{request,response}/<route>/` | `<Partner><Route>Request`, `<Partner><Route>Response` | only the integration |

- One request and one response per endpoint, never shared, even when the fields are equal today.
- DTOs, operations and models are classes, not `record`, one per file.
- The request converts itself to an operation (`toOperation`); the response builds itself from a model or domain (`from`).
- A domain entity, database entity or domain enum never appears in a DTO of another family.

### Controller

```java
@PostMapping
public ResponseEntity<CreateOrderResponse> create(
    @PathVariable String tenantId, @Valid @RequestBody CreateOrderRequest body) {
  var order = createOrderUseCase.execute(body.toOperation(tenantId));
  return ResponseEntity.status(HttpStatus.CREATED).body(CreateOrderResponse.from(order));
}
```

Document each route (summary, every status with its error codes, required permission) and declare its permission.

### Job and listener

As thin as a controller: the trigger, a lock or log, one call.

```java
@Component
@RequiredArgsConstructor
public class ExpireOrdersJob {

  private final OrderService orderService;

  @Scheduled(cron = "${app.orders.expire.cron}")
  public void expire() {
    orderService.expireOverdue();
  }
}
```

```java
@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
public void onPaymentConfirmed(PaymentConfirmed event) {
  orderService.markPaid(event.orderId());
}
```

A listener that runs after commit logs its own failure with ids only: the fact is already saved, so it must not fail whoever produced it.

### Between modules

The internal gateway is to another module what a controller is to a client.

- Interface in `gateway/internal/` (suffix `InternalGateway`), implementation in `impl/` (suffix `InternalGatewayImpl`).
- Payloads in `payload/internal/`. Other modules see only these, so `core` can change without breaking them.
- A domain enum does not cross modules: the payload has its own mirror and the implementation converts.
- The implementation calls services, never data access.
- References between modules are identifiers with no database foreign key; the write validates them through the owner's gateway.
- No side door (a shared "spi" folder, or importing another module's `core`). The exception types are the usual accepted exception; state any other in `AGENTS.md`.

```java
public interface CustomerInternalGateway {
  CustomerInternalResponse getCustomer(String tenantId, String customerId);
}
```

**Inverted contract:** when module A needs an answer that several modules can give, A declares the interface and payloads in its own `entrypoint`, and each owner implements it. This avoids A depending on all of them.

## Partner integration

One pure gateway per API: it calls the client, copies fields and translates the HTTP error. What to send, what each status means and token renewal stay in `core`. `core` imports no HTTP client and no partner DTO. Details: [`new-feign-integration`](../../skills/back/new-feign-integration/SKILL.md).

Status changes with many guards and side effects: [`state-flows`](state-flows.md).

## Ownership

Keep a table in the project's docs with one row per module: what it owns and what it does not own. It answers "where does this go" before any class is written.

| Module | Owns | Does not own |
|--------|------|--------------|
| `auth` | sign-in, sessions, tokens | roles and permissions |
| `users` | people, roles, permissions | passwords, sessions |
| `orders` | the order and its steps | payment, stock |
| `common` | cross-cutting infrastructure | any business rule |

Code wins over the table; when they diverge, fix the table.

## Enforce it

Whatever can be checked becomes an architecture test that breaks the build:

- controller does not use data access;
- internal gateway implementation does not use data access;
- a module does not import another's `dataprovider` or `core`;
- scheduled annotations only in `job/`;
- classes in `operation/<verb>/` carry the suffix.

## Common mistakes

| Mistake | Fix |
|---------|-----|
| Controller injects the data gateway "just for one read" | add the method to the service |
| Use case that only forwards | delete it and call the service |
| Service holding the business `if`s | move them into the entity |
| Another module's entity imported to avoid a payload | add an internal payload |
| HTTP request type passed down into `core` | convert to an `operation` |
| New package named after a business event | put it under the domain that owns it |
| Empty packages created "for later" | create with the first class |
