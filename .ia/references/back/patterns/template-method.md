# Template Method

Back to the [index](../design-patterns.md).

> **Example, not the project.** Names, classes and paths are invented. Paths say where each piece goes; use the project's names.

[Explanation](https://refactoring.guru/design-patterns/template-method). The abstract class owns the order of the steps, in a `final` method. Subclasses fill only what varies, so none can skip a step.

**Where it goes:** the flows in `core/service/<action>/`, one folder per flow family; enums and entities in `core/domain/`; what leaves the module (database, partner, hardware) behind a gateway in `dataprovider/gateway/`.

Before: `refundCard` and `refundCash` repeat "check, give back, mark, save", and one day one of them forgets to save.

After:

```text
payments/core/
  domain/PaymentMethod
  domain/Payment
  exceptions/PaymentException
  service/refund/
    RefundFlow            the fixed steps
    CardRefundFlow        gives back through the provider
    CashRefundFlow        gives back from the cash drawer
  factory/RefundFlowFactory
payments/dataprovider/gateway/
  PaymentPersistenceGateway
  PaymentProviderGateway
  CashDrawerGateway
```

`payments/core/domain/PaymentMethod.java`:

```java
@Getter
@RequiredArgsConstructor
public enum PaymentMethod {
  CARD("Card"),
  CASH("Cash");

  private final String description;
}
```

`payments/core/domain/Payment.java`:

```java
@Getter
@RequiredArgsConstructor
public class Payment {

  private final String id;
  private final String providerId;
  private final PaymentMethod method;
  private final long amountCents;
  private boolean refunded;

  public void requireRefundable() {
    if (refunded) {
      throw new PaymentException(ApiError.createApiError("Already refunded", 409, "ALREADY_REFUNDED"));
    }
  }

  public void markRefunded() {
    this.refunded = true;
  }
}
```

`payments/core/exceptions/PaymentException.java`:

```java
public class PaymentException extends ApiException {

  public PaymentException(ApiError error) {
    super(error);
  }
}
```

`payments/dataprovider/gateway/PaymentPersistenceGateway.java`:

```java
public interface PaymentPersistenceGateway {

  void save(Payment payment);
}
```

`payments/dataprovider/gateway/PaymentProviderGateway.java`:

```java
public interface PaymentProviderGateway {

  void refund(String providerId);
}
```

`payments/dataprovider/gateway/CashDrawerGateway.java`:

```java
public interface CashDrawerGateway {

  void withdraw(long amountCents);
}
```

`payments/core/service/refund/RefundFlow.java`:

```java
@Slf4j
@RequiredArgsConstructor
public abstract class RefundFlow {

  private final PaymentPersistenceGateway paymentPersistenceGateway;

  public final void refund(Payment payment) {
    payment.requireRefundable();
    giveBack(payment);
    payment.markRefunded();
    paymentPersistenceGateway.save(payment);
    log.info("[RefundFlow][refund] Payment {} refunded by {}", payment.getId(), method().getDescription());
  }

  public abstract PaymentMethod method();

  protected abstract void giveBack(Payment payment);
}
```

`payments/core/service/refund/CardRefundFlow.java`:

```java
@Service
public class CardRefundFlow extends RefundFlow {

  private final PaymentProviderGateway paymentProviderGateway;

  public CardRefundFlow(PaymentPersistenceGateway persistenceGateway, PaymentProviderGateway providerGateway) {
    super(persistenceGateway);
    this.paymentProviderGateway = providerGateway;
  }

  @Override
  public PaymentMethod method() {
    return PaymentMethod.CARD;
  }

  @Override
  protected void giveBack(Payment payment) {
    paymentProviderGateway.refund(payment.getProviderId());
  }
}
```

`payments/core/service/refund/CashRefundFlow.java`:

```java
@Service
public class CashRefundFlow extends RefundFlow {

  private final CashDrawerGateway cashDrawerGateway;

  public CashRefundFlow(PaymentPersistenceGateway persistenceGateway, CashDrawerGateway cashDrawerGateway) {
    super(persistenceGateway);
    this.cashDrawerGateway = cashDrawerGateway;
  }

  @Override
  public PaymentMethod method() {
    return PaymentMethod.CASH;
  }

  @Override
  protected void giveBack(Payment payment) {
    cashDrawerGateway.withdraw(payment.getAmountCents());
  }
}
```

- Keep the variable steps few. Many hooks, or a subclass overriding a step with nothing, means the flows are not the same: split them.
- The abstract class gets what the fixed steps need; each subclass gets what only it needs.
