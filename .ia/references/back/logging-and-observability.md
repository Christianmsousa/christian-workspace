# Logs and observability

Read it when adding a log, a metric or an integration.

> **Example, not the project.** Use what the project already has for correlation, format and metrics before adding any.

## Log pattern

`[Class][method] message`, so a search shows the whole flow.

```java
log.info("[OrderService][place] Order {} placed", order.getId());
log.error("[PaymentService][charge] Payment {} left pending", payment.getId(), exception);
```

| Level | When |
|---|---|
| `error` | someone has to act: the operation failed and nothing retries it |
| `warn` | unexpected but handled: retry, fallback, refused by a rule that should be rare |
| `info` | business facts: created, paid, cancelled |
| `debug` | detail for local investigation |

- Always the id of what is being handled.
- Placeholders (`{}`), never string concatenation.
- The exception is the last argument, so the stack trace is kept.
- Log once: where it is handled, not at every layer it passes.

## Never in a log

Password, token, secret, card number, full document, address, raw request or response body. When the value is needed to find a record, mask it.

`common/logging/Masks.java`:

```java
@NoArgsConstructor(access = AccessLevel.PRIVATE)
public final class Masks {

  public static String lastFour(String value) {
    if (value == null || value.length() <= 4) {
      return "****";
    }
    return "****" + value.substring(value.length() - 4);
  }
}
```

## Correlation id

One id per request, in every log line and passed to partners.

`common/logging/CorrelationIdFilter.java`:

```java
@Component
public class CorrelationIdFilter extends OncePerRequestFilter {

  public static final String HEADER = "X-Correlation-Id";

  @Override
  protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
      throws ServletException, IOException {
    var received = request.getHeader(HEADER);
    var id = received != null && received.matches("[\\w-]{1,64}") ? received : UUID.randomUUID().toString();
    MDC.put("correlationId", id);
    response.setHeader(HEADER, id);
    try {
      chain.doFilter(request, response);
    } finally {
      MDC.remove("correlationId");
    }
  }
}
```

A received id is accepted only in a safe shape, so nobody writes into the log. Add it to the pattern:

```yaml
logging:
  pattern:
    level: "%5p [%X{correlationId:-}]"
```

To a partner, the Feign configuration of the client sends it with a `RequestInterceptor`. Jobs and listeners set their own id at the start and remove it at the end.

## Metrics

Partner failures are counted apart from ours: the `424` of the [integration skill](../../skills/back/new-feign-integration/SKILL.md) is what separates them.

`common/metrics/IntegrationMetrics.java`:

```java
@Component
@RequiredArgsConstructor
public class IntegrationMetrics {

  private final MeterRegistry meterRegistry;

  public void failure(String partner, int status) {
    meterRegistry.counter("integration.failures", "partner", partner, "status", String.valueOf(status)).increment();
  }
}
```

Call it where the integration exception is handled. Tags have few possible values: never an id, document or URL with parameters.

| Watch | Alert when |
|---|---|
| `http.server.requests` with 5xx | our service is failing |
| 424 and `integration.failures` | a partner is failing |
| latency percentiles by route | slower than usual |
| pending or dead-letter items | work is accumulating |
