---
name: new-endpoint
description: Use when asked to create a REST endpoint, controller method or API route. Covers route, payloads, service or use case, permission, errors, API collection entry and tests.
---

# New endpoint

Deliver everything in one pass. A controller without its payloads, or payloads without the collection entry, is unfinished.

## 1. Find what exists

- The controller of the subject, and the closest endpoint to copy.
- The service or use case that already does part of it.
- The folder of the request collection and its next order number.

## 2. Decide

| Question | Reference |
|----------|-----------|
| Service (one domain) or use case (several) | [`layers`](../../../references/back/layers.md) |
| Route, parameters, statuses, pagination, idempotency | [`api-contract`](../../../references/back/api-contract.md) |
| Permission, object check, errors | [`authorization-and-errors`](../../../references/back/authorization-and-errors.md) |

## 3. Controller

Shape (Java; see [`java-spring`](../../../stacks/java-spring.md), or the neighbouring controller for another stack). Read one, create and list, inside the controller of `/api/v1/companies/{company_id}/orders`:

```java
@GetMapping("/{order_id}")
@Operation(summary = "Get an order")
@ApiResponses({
    @ApiResponse(responseCode = "200", description = "Found"),
    @ApiResponse(responseCode = "404", description = "Order not found")
})
@Auth({Permission.ORDER_VIEW})
public ResponseEntity<GetOrderResponse> get(
    @PathVariable("company_id") String companyId,
    @PathVariable("order_id") String orderId,
    HttpServletRequest request
) {
    var userId = currentUser.id(request);
    var order = orderService.get(companyId, userId, orderId);
    return ResponseEntity.ok(GetOrderResponse.from(order));
}

@PostMapping
@Auth({Permission.ORDER_WRITE})
public ResponseEntity<CreateOrderResponse> create(
    @PathVariable("company_id") String companyId,
    @Valid @RequestBody CreateOrderRequest body,
    HttpServletRequest request
) {
    var userId = currentUser.id(request);
    var order = createOrderUseCase.execute(body.toOperation(companyId, userId));
    return ResponseEntity.status(HttpStatus.CREATED).body(CreateOrderResponse.from(order));
}

@GetMapping
@Auth({Permission.ORDER_VIEW})
public ResponseEntity<PageResponse<ListOrdersResponse>> list(
    @PathVariable("company_id") String companyId,
    @RequestParam(value = "branch_id", required = false) String branchId,
    @RequestParam(value = "next_cursor", required = false) String nextCursor,
    @RequestParam(value = "page_size", defaultValue = "20") @Max(100) int pageSize,
    HttpServletRequest request
) {
    var userId = currentUser.id(request);
    var page = orderService.list(companyId, userId, branchId, nextCursor, pageSize);
    return ResponseEntity.ok(PageResponse.from(page, ListOrdersResponse::from));
}
```

It only reads input, calls once and maps the result. The caller's identity comes from the verified session.

## 4. Payloads

One type per file. The casing shown is an example; use the declared one.

```java
@Getter @Builder
@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public class GetOrderResponse {
    private String id;
    private String status;

    public static GetOrderResponse from(Order order) {
        return GetOrderResponse.builder().id(order.getId()).status(order.getStatus().name()).build();
    }
}

@Getter @Builder
public class CreateOrderResponse {
    private String id;

    public static CreateOrderResponse from(Order order) {
        return CreateOrderResponse.builder().id(order.getId()).build();
    }
}

@Getter @Builder
public class ListOrdersResponse {
    private String id;
    private String status;

    public static ListOrdersResponse from(OrderSummary summary) {
        return ListOrdersResponse.builder().id(summary.getId()).status(summary.getStatus().name()).build();
    }
}

@Getter @NoArgsConstructor @AllArgsConstructor
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public class CreateOrderRequest {
    @NotBlank private String branchId;
    @NotBlank private String customerId;
    @NotEmpty @Valid private List<CreateOrderRequestLine> lines;

    public OrderCreate toOperation(String companyId, String userId) {
        return OrderCreate.builder()
            .companyId(companyId)
            .userId(userId)
            .branchId(branchId)
            .customerId(customerId)
            .lines(lines.stream().map(CreateOrderRequestLine::toOperation).toList())
            .build();
    }
}
```

`PageResponse` is the single page envelope of the API: reuse the project's, do not create one per listing. `OrderCreate` lives in `operation/create`, `OrderSummary` and `Page` in `model`, `Order` in `domain`.

## 5. Service and use case

```java
public Order get(String companyId, String userId, String orderId) {
    var order = orderPersistenceGateway.findByIdAndCompanyId(orderId, companyId)
        .orElseThrow(() -> new OrderNotFoundException(orderId));
    orderAccess.requireOrderAccess(userId, companyId, order);
    return order;
}

public Page<OrderSummary> list(String companyId, String userId, String branchId, String nextCursor, int pageSize) {
    var query = OrderSearchQuery.builder()
        .companyId(companyId)
        .branchIds(orderAccess.allowedBranchIds(userId, companyId, branchId))
        .nextCursor(nextCursor)
        .pageSize(pageSize)
        .build();
    return orderPersistenceGateway.search(query);
}
```

Creating consults the customer module, so it is a use case:

```java
public Order execute(OrderCreate operation) {
    customerInternalGateway.getCustomer(operation.getCompanyId(), operation.getCustomerId());
    var order = Order.open(operation);
    orderAccess.requireOrderAccess(operation.getUserId(), operation.getCompanyId(), order);
    return orderPersistenceGateway.save(order);
}
```

An unknown customer in the body answers 400, not 404. A create that a client may retry also takes an idempotency key ([`api-contract`](../../../references/back/api-contract.md#writes-that-may-repeat)).

## 6. Collection entry

Add it in the same change: skill [`sync-api-collection`](../sync-api-collection/SKILL.md).

## 7. Verify

- Tests: success, validation, missing resource, denied permission, another tenant.
- Architecture and contract tests.

## Checklist

- [ ] Own request and response
- [ ] Permission declared and object checked
- [ ] Parameters named explicitly
- [ ] Errors are dedicated, handled and documented
- [ ] Listing uses the single envelope
- [ ] Collection updated
- [ ] Tests run

## Output

```text
Route: <METHOD path> (permission; scope)
Files: <one per line>
Request and response: <complete JSON>
Errors: <status and code>
Run: <commands and result>
Not verified: <items>
```
