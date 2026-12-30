# Strategy

Back to the [index](../design-patterns.md).

> **Example, not the project.** Names, classes and paths are invented. Paths say where each piece goes; use the project's names.

`OrderException` is the one of [chain of responsibility](chain-of-responsibility.md).

[Explanation](https://refactoring.guru/design-patterns/strategy). The whole algorithm changes by type. Interface, one class per variation, and the enum says which is which.

**Where it goes:** `core/service/<calculation>/`, with the interface, one class per variation and the class that picks them; the enum in `core/domain/`.

```text
orders/core/
  domain/ShippingType
  service/freight/
    FreightStrategy
    FlatFreightStrategy
    DistanceFreightStrategy
    FreightCalculator          picks and calls
```

`orders/core/domain/ShippingType.java`:

```java
@Getter
@RequiredArgsConstructor
public enum ShippingType {
  FLAT("Flat rate"),
  BY_DISTANCE("By distance");

  private final String description;
}
```

`orders/core/service/freight/FreightStrategy.java`:

```java
public interface FreightStrategy {

  ShippingType type();

  long costCents(int kilometers);
}
```

`orders/core/service/freight/FlatFreightStrategy.java`:

```java
@Component
public class FlatFreightStrategy implements FreightStrategy {

  @Override
  public ShippingType type() {
    return ShippingType.FLAT;
  }

  @Override
  public long costCents(int kilometers) {
    return 1_500;
  }
}
```

`orders/core/service/freight/DistanceFreightStrategy.java`:

```java
@Component
public class DistanceFreightStrategy implements FreightStrategy {

  @Override
  public ShippingType type() {
    return ShippingType.BY_DISTANCE;
  }

  @Override
  public long costCents(int kilometers) {
    return 500L + 120L * kilometers;
  }
}
```

`orders/core/service/freight/FreightCalculator.java`:

```java
@Component
public class FreightCalculator {

  private final Map<ShippingType, FreightStrategy> strategies;

  public FreightCalculator(List<FreightStrategy> strategies) {
    this.strategies = strategies.stream().collect(Collectors.toMap(FreightStrategy::type, Function.identity()));
  }

  public long costCents(ShippingType type, int kilometers) {
    var strategy = strategies.get(type);
    if (strategy == null) {
      throw new OrderException(
          ApiError.createApiError("No freight for " + type.getDescription(), 422, "FREIGHT_NOT_AVAILABLE"));
    }
    return strategy.costCents(kilometers);
  }
}
```

Shared steps with one difference: Template Method. A different algorithm: Strategy. Only a value differs: put it in the [enum](../layers.md#enums), no class at all.
