# Chain of Responsibility

Back to the [index](../design-patterns.md).

> **Example, not the project.** Names, classes and paths are invented. Paths say where each piece goes; use the project's names.

[Explanation](https://refactoring.guru/design-patterns/chain-of-responsibility). Independent checks, one class each, run in order. The first failure stops.

**Where it goes:** inside the module that owns the rule, in the core: the links and the chain in `core/service/validation/`, next to the service that calls the chain. Never in the entrypoint or the data provider; a link that needs data asks a gateway.

Before: every new rule edits the service.

```java
if (!order.hasStock()) { throw ... }
if (order.exceedsCreditLimit()) { throw ... }
// and the next one, and the next one
```

After:

```text
orders/core/
  domain/SalesOrder
  exceptions/OrderException
  service/validation/
    OrderValidator              the link
    StockValidator
    CreditLimitValidator
    OrderValidationChain        runs them in order
  service/OrderService          calls the chain
```

`orders/core/domain/SalesOrder.java`:

```java
@Getter
@RequiredArgsConstructor
public class SalesOrder {

  private final long totalCents;
  private final long availableCreditCents;
  private final int requestedQuantity;
  private final int stockQuantity;

  public boolean hasStock() {
    return requestedQuantity <= stockQuantity;
  }

  public boolean exceedsCreditLimit() {
    return totalCents > availableCreditCents;
  }
}
```

`orders/core/exceptions/OrderException.java`:

```java
public class OrderException extends ApiException {

  public OrderException(ApiError error) {
    super(error);
  }
}
```

`orders/core/service/validation/OrderValidator.java`:

```java
public interface OrderValidator {

  void validate(SalesOrder order);
}
```

`orders/core/service/validation/StockValidator.java`:

```java
@Order(1)
@Component
public class StockValidator implements OrderValidator {

  @Override
  public void validate(SalesOrder order) {
    if (!order.hasStock()) {
      throw new OrderException(ApiError.createApiError("Not enough stock", 422, "OUT_OF_STOCK"));
    }
  }
}
```

`orders/core/service/validation/CreditLimitValidator.java`:

```java
@Order(2)
@Component
public class CreditLimitValidator implements OrderValidator {

  @Override
  public void validate(SalesOrder order) {
    if (order.exceedsCreditLimit()) {
      throw new OrderException(ApiError.createApiError("Credit limit exceeded", 422, "CREDIT_LIMIT_EXCEEDED"));
    }
  }
}
```

`orders/core/service/validation/OrderValidationChain.java`:

```java
@Component
@RequiredArgsConstructor
public class OrderValidationChain {

  private final List<OrderValidator> validators;

  public void validate(SalesOrder order) {
    validators.forEach(validator -> validator.validate(order));
  }
}
```

`orders/core/service/OrderService.java`:

```java
@Slf4j
@Service
@RequiredArgsConstructor
public class OrderService {

  private final OrderValidationChain orderValidationChain;

  public void place(SalesOrder order) {
    orderValidationChain.validate(order);
    log.info("[OrderService][place] Order validated, total {}", order.getTotalCents());
  }
}
```

- **New rule:** one class with `@Order`. Nothing else changes.
- Spring injects the list already sorted. Cheap checks first; checks that call the database or a partner last.
- Do not use it when a rule needs the result of the previous one: that is a flow, written in order in the service.
