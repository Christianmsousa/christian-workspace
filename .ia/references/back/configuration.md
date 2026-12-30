# Configuration: `application.yml`

Read it before adding a property. Spring reference: [externalized configuration](https://docs.spring.io/spring-boot/reference/features/external-config.html).

> **Example, not the project.** Follow the property names and files the project already has.

## Files

```text
src/main/resources/
  application.yml           what every environment shares; no secret, no local address
  application-local.yml     running on your machine
src/test/resources/
  application-test.yml      tests
```

The profile file overrides only what differs. Run locally with the profile:

```bash
SPRING_PROFILES_ACTIVE=local ./mvnw spring-boot:run
```

## Shared

`application.yml`:

```yaml
spring:
  application:
    name: orders
  datasource:
    url: ${DB_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}

app:
  orders:
    expiration: 30m
    max-items: 100
```

`${NAME}` without a default: a missing variable stops the startup. Never add a default to a secret.

## Local

`application-local.yml`:

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/orders
    username: orders
    password: orders

logging:
  level:
    com.example.orders: DEBUG
```

It may be committed only with values of the local containers. A real token or a shared environment password never goes into a file of the repository: use an environment variable or a file listed in `.gitignore`.

## Reading a property

One typed class per group. No `@Value` spread over services.

`orders/config/OrderProperties.java`:

```java
@Getter
@Setter
@Validated
@ConfigurationProperties("app.orders")
public class OrderProperties {

  @NotNull
  private Duration expiration;

  @Min(1)
  private int maxItems;
}
```

Turn it on with `@EnableConfigurationProperties(OrderProperties.class)` in a configuration of the module.

## Rules

| Rule | Why |
|---|---|
| Own properties under `app.` | do not mix with the framework's |
| Times and sizes with unit (`5s`, `30m`, `10MB`) | no guessing milliseconds |
| Validate the properties class | fails at startup, not in the first request |
| A new variable also goes to the example environment file and the deploy configuration | otherwise it breaks only in production |
| No `if` by profile name in code | change the property, not the code |
