# Factory

Back to the [index](../design-patterns.md).

> **Example, not the project.** Names, classes and paths are invented. Paths say where each piece goes; use the project's names.

`Payment`, `PaymentException` and `RefundFlow` are the ones of [template method](template-method.md).

[Explanation](https://refactoring.guru/design-patterns/factory-method). Chooses the implementation by a value. It only chooses; it decides no business rule.

**Where it goes:** `core/factory/` of the module that owns the implementations. The caller is the core service; a controller never picks an implementation.

Before: `switch (payment.getMethod())` in every place that refunds.

`payments/core/factory/RefundFlowFactory.java`:

```java
@Component
public class RefundFlowFactory {

  private final Map<PaymentMethod, RefundFlow> flows;

  public RefundFlowFactory(List<RefundFlow> flows) {
    this.flows = flows.stream().collect(Collectors.toMap(RefundFlow::method, Function.identity()));
  }

  public RefundFlow of(PaymentMethod method) {
    var flow = flows.get(method);
    if (flow == null) {
      throw new PaymentException(
          ApiError.createApiError("No refund for " + method.getDescription(), 422, "REFUND_NOT_AVAILABLE"));
    }
    return flow;
  }
}
```

The caller is one line:

```java
refundFlowFactory.of(payment.getMethod()).refund(payment);
```

- **New method:** one enum value and one `RefundFlow`. The factory and the caller do not change.
- Two implementations with the same key fail at startup, which is what you want.

## Generic factory

When several factories repeat the same map and the same "not found", write it once with generics. Each factory only declares its types; each creator builds in its own way.

```text
common/factory/
  Creator<K, S, R>          how one variation is built
  GenericFactory<K, S, R>   picks the creator and calls it, written once
payments/core/
  domain/ReceiptType
  model/receipt/ReceiptContext     everything a creator may need
  model/receipt/Receipt
  factory/receipt/
    SaleReceiptCreator
    RefundReceiptCreator
    ReceiptFactory          declares the types, nothing else
```

`K` is what chooses (an enum), `S` what you build from, `R` what comes out.

`common/factory/Creator.java`:

```java
public interface Creator<K, S, R> {

  K key();

  R create(S source);
}
```

`common/factory/GenericFactory.java`:

```java
public abstract class GenericFactory<K, S, R> {

  private final Map<K, Creator<K, S, R>> creators;

  protected GenericFactory(List<? extends Creator<K, S, R>> creators) {
    this.creators = creators.stream().collect(Collectors.toMap(Creator::key, Function.identity()));
  }

  public R create(K key, S source) {
    var creator = creators.get(key);
    if (creator == null) {
      throw new ApiException(ApiError.createApiError("Nothing to create for " + key, 422, "TYPE_NOT_SUPPORTED"));
    }
    return creator.create(source);
  }
}
```

`payments/core/domain/ReceiptType.java`:

```java
@Getter
@RequiredArgsConstructor
public enum ReceiptType {
  SALE("Sale receipt"),
  REFUND("Refund receipt");

  private final String description;
}
```

## Factory with context

When building needs more than one value, pass a context object instead of growing the parameter list. Every creator receives the same context and reads what it needs; a new input is a new field, and no signature changes.

`payments/core/model/receipt/ReceiptContext.java`:

```java
@Getter
@Builder
public class ReceiptContext {

  private final Payment payment;
  private final String storeName;
  private final String operatorName;
}
```

`payments/core/model/receipt/Receipt.java`:

```java
@Getter
@Builder
public class Receipt {

  private final String title;
  private final String issuedBy;
  private final long amountCents;
}
```

`payments/core/factory/receipt/SaleReceiptCreator.java`:

```java
@Component
public class SaleReceiptCreator implements Creator<ReceiptType, ReceiptContext, Receipt> {

  @Override
  public ReceiptType key() {
    return ReceiptType.SALE;
  }

  @Override
  public Receipt create(ReceiptContext context) {
    return Receipt.builder()
        .title(key().getDescription())
        .issuedBy(context.getStoreName())
        .amountCents(context.getPayment().getAmountCents())
        .build();
  }
}
```

`payments/core/factory/receipt/RefundReceiptCreator.java`:

```java
@Component
public class RefundReceiptCreator implements Creator<ReceiptType, ReceiptContext, Receipt> {

  @Override
  public ReceiptType key() {
    return ReceiptType.REFUND;
  }

  @Override
  public Receipt create(ReceiptContext context) {
    return Receipt.builder()
        .title(key().getDescription() + " of " + context.getPayment().getId())
        .issuedBy(context.getStoreName() + " - " + context.getOperatorName())
        .amountCents(-context.getPayment().getAmountCents())
        .build();
  }
}
```

`payments/core/factory/receipt/ReceiptFactory.java`:

```java
@Component
public class ReceiptFactory extends GenericFactory<ReceiptType, ReceiptContext, Receipt> {

  public ReceiptFactory(List<Creator<ReceiptType, ReceiptContext, Receipt>> creators) {
    super(creators);
  }
}
```

The caller builds the context once:

```java
var context = ReceiptContext.builder()
    .payment(payment)
    .storeName(store.getName())
    .operatorName(operator.getName())
    .build();

var receipt = receiptFactory.create(ReceiptType.REFUND, context);
```

The context is immutable data, built per call. No service, repository or request-scoped holder inside it: a creator that needs data receives it, it does not fetch it.

Another module reuses the base with its own types, such as `GenericFactory<Channel, SalesOrder, Message>`: one factory class and one creator per channel. The generic types also keep Spring from mixing creators of different factories.
