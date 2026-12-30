---
name: new-feign-integration
description: Use when the user asks to integrate a partner HTTP API with OpenFeign (new client, new partner endpoint, error decoder, Feign config, partner DTOs). Covers mapping the partner, the package layout, one config per client, the two-method ErrorDecoder, the status code enum, our exceptions with ApiError, retry by status, DTO naming and tests.
---

# New Feign integration

Follow this when adding or changing a partner integration. Read one existing integration of the project before writing code and copy its shape. Partner facts (fields, codes, error bodies) come from the partner docs or MCP, never from memory; mark anything unconfirmed as "to confirm" in the spec.

Everything needed for an integration is in this file.

> **The code here is an example, not the project.** Names, classes and paths are invented. Do not search for them: find the matching module of the project and use its names.
>
> Paths say **where each piece goes** (layer and folder), not what already exists. If the module has no such folder, create it in that layer.

## Rules that are never broken

- **No generic exception**: never `IllegalArgumentException`, `IllegalStateException`, `RuntimeException` or `Exception`. Always an exception of ours extending `ApiException` and carrying an `ApiError`.
- One error decoder per API. Retry by Spring annotation (Feign retryer only as the alternative, never both). The body is never logged.

## Step 0 — Map the partner

Before any class, from the partner's documentation:

1. The API project: hosts, versions, environments, authentication, rate limits.
2. One row per route: method, path, idempotency, timeout, success response.
3. The error body: where the code and the message are.
4. The status code table: every documented status, its meaning, and whether it is retryable.

Show both tables in the plan before code:

| Route | Method and path | Idempotent | Timeout | Success |
|-------|-----------------|------------|---------|---------|

| Status | Partner code | Meaning | Our exception | Retryable |
|--------|--------------|---------|---------------|-----------|

## Step 1 — Layout

```text
common/
  api/
    ApiError, ErrorDetail, ApiExceptionHandler      see java-errors
  exception/                    ApiException, IntegrationException, IntegrationRetryableException,
                                  IntegrationErrorType
<module>/
  core/
    service/                      decides what to send and what each status means
    exception/                    <Module>Exception
  entrypoint/
    controller/                   webhook routes of the partner
  dataprovider/
    gateway/                      <Partner>Gateway: interface the core calls, returns core models
    integration/
      support/                    shared by every partner
        PartnerFeignConfigBase, ErrorSanitizer
      <partner>/
        config/                   properties, header constants, webhook signature
        <partner>GatewayImpl
        <api>/<version>/
          client/                 <Partner><Api>FeignClient, one per host + authentication + version
          config/                 <Partner><Api>FeignConfig: decoder, log level, timeouts, headers
          exception/              <Partner><Api>ErrorDecoder, ErrorResponse (+ parts), ErrorType
          request/<route>/        one request per route
          response/<route>/       one response per route
```

- A client holds many routes. A new client appears only when the host, the authentication or the version changes.
- `contextId` of the `@FeignClient` carries the API and version (`acme-payments-v1`). `configuration` is that API's config.
- Header names live in a constants class. Never repeat a header string in a client.
- Partner-wide code (properties, webhook signature, helpers) stays outside the version folder.

`payments/dataprovider/integration/acme/payments/v1/client/AcmePaymentsFeignClient.java`:

```java
@FeignClient(
    name = "acme-payments",
    contextId = "acme-payments-v1",
    url = "${app.partners.acme.payments.url}",
    configuration = AcmePaymentsFeignConfig.class)
public interface AcmePaymentsFeignClient {

  @PostMapping("/v1/charges")
  AcmeCreateChargeResponse createCharge(
      @RequestHeader(AcmeHeaders.IDEMPOTENCY_KEY) String key,
      @RequestBody AcmeCreateChargeRequest request);
}
```

## Step 2 — FeignConfig (one per client)

The config is the single place that says how the client behaves. Shared behaviour (sanitizing logger, log level, timeouts without redirects, no Feign retry by default, common headers) lives in a base class; each config adds only what is specific: the decoder and, when needed, an encoder or an auth interceptor.

`payments/dataprovider/integration/support/PartnerFeignConfigBase.java`:

```java
public abstract class PartnerFeignConfigBase {

  @Bean
  public Retryer retryer() {
    return Retryer.NEVER_RETRY;
  }

  protected Request.Options timeouts(Duration connectTimeout, Duration readTimeout) {
    var followRedirects = false;
    return new Request.Options(connectTimeout, readTimeout, followRedirects);
  }
}
```

The config of one client, with its properties and log:

`payments/dataprovider/integration/acme/config/AcmePaymentsProperties.java`:

```java
@Getter
@Setter
@ConfigurationProperties("app.partners.acme.payments")
public class AcmePaymentsProperties {

  private String url;
  private String token;
  private Duration connectTimeout;
  private Duration readTimeout;
  private Logger.Level logLevel = Logger.Level.BASIC;
}
```

The `config/` folder of the partner holds what every API of that partner shares:

```text
payments/dataprovider/integration/acme/config/
  AcmePaymentsProperties      values of application.yml
  AcmeConfiguration           turns the properties on
  AcmeHeaders                 header names
  AcmeWebhookSignature        checks what the partner sends us
```

`src/main/resources/application.yml`:

```yaml
app:
  partners:
    acme:
      webhook-secret: ${ACME_WEBHOOK_SECRET}
      payments:
        url: ${ACME_PAYMENTS_URL}
        token: ${ACME_PAYMENTS_TOKEN}
        connect-timeout: 2s
        read-timeout: 5s
        log-level: BASIC
```

`payments/dataprovider/integration/acme/config/AcmeConfiguration.java`:

```java
@Configuration
@EnableConfigurationProperties(AcmePaymentsProperties.class)
public class AcmeConfiguration {
}
```

`payments/dataprovider/integration/acme/config/AcmeHeaders.java`:

```java
@NoArgsConstructor(access = AccessLevel.PRIVATE)
public final class AcmeHeaders {

  public static final String IDEMPOTENCY_KEY = "Idempotency-Key";
  public static final String SIGNATURE = "Acme-Signature";
}
```

`payments/dataprovider/integration/acme/config/AcmeWebhookSignature.java`:

```java
@Component
public class AcmeWebhookSignature {

  private final SecretKeySpec key;

  public AcmeWebhookSignature(@Value("${app.partners.acme.webhook-secret}") String secret) {
    this.key = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
  }

  public boolean matches(byte[] rawBody, String signature) {
    try {
      var mac = Mac.getInstance(key.getAlgorithm());
      mac.init(key);
      var expected = HexFormat.of().formatHex(mac.doFinal(rawBody));
      return MessageDigest.isEqual(
          expected.getBytes(StandardCharsets.UTF_8), signature.getBytes(StandardCharsets.UTF_8));
    } catch (GeneralSecurityException exception) {
      throw new IntegrationException(
          ApiError.createApiError("Could not check the signature", 500, "SIGNATURE_CHECK_FAILED"),
          AcmeErrorType.INTERNAL_SERVER_ERROR, 500, null);
    }
  }
}
```

The header name, algorithm and encoding of the signature come from the partner's documentation.

`payments/dataprovider/integration/acme/payments/v1/config/AcmePaymentsFeignConfig.java`:

```java
public class AcmePaymentsFeignConfig extends PartnerFeignConfigBase {

  @Bean
  public Request.Options options(AcmePaymentsProperties properties) {
    return timeouts(properties.getConnectTimeout(), properties.getReadTimeout());
  }

  @Bean
  public Logger.Level logLevel(AcmePaymentsProperties properties) {
    var level = properties.getLogLevel();
    return level == Logger.Level.FULL ? Logger.Level.HEADERS : level;
  }

  @Bean
  public Logger logger() {
    return new PartnerFeignLogger();
  }

  @Bean
  public ErrorDecoder errorDecoder() {
    return new AcmeErrorDecoder();
  }

  @Bean
  public RequestInterceptor authentication(AcmePaymentsProperties properties) {
    return template -> template.header("Authorization", "Bearer " + properties.getToken());
  }
}
```

`payments/dataprovider/integration/support/PartnerFeignLogger.java`:

```java
@Slf4j
public class PartnerFeignLogger extends Logger {

  @Override
  protected void log(String configKey, String format, Object... args) {
    var line = ErrorSanitizer.sanitize(String.format(format, args), 500);
    log.info("[PartnerFeignLogger][log] {} {}", configKey, line);
  }
}
```

Every line passes through the sanitizer, because `HEADERS` prints `Authorization`; `BASIC` (method, URL, status, time) is the default.

- No `@Configuration` on a client config: it would leak to every client.
- Timeouts and log level come from typed properties (`app.partners.<partner>.<api>.connect-timeout-millis`, `read-timeout-millis`, `log-level`), not from the global Feign properties.
- Secrets have no default value. The body is never logged: cap the level at `HEADERS`.

## Step 3 — The ErrorDecoder has exactly two methods

`payments/dataprovider/integration/acme/payments/v1/exception/AcmeErrorDecoder.java`:

```java
@Slf4j
public class AcmeErrorDecoder implements ErrorDecoder {

  private final ObjectMapper objectMapper = new ObjectMapper();

  @Override
  public Exception decode(String methodKey, Response response) {
    var rawBody = readBody(response);
    var message = ErrorSanitizer.sanitize(rawBody, 500);
    var code = "UNPARSEABLE_BODY";
    try {
      code = objectMapper.readValue(rawBody, AcmeErrorResponse.class).firstCode();
    } catch (JsonProcessingException e) {
      log.warn("[AcmeErrorDecoder][decode] Unparseable error body from {}", methodKey);
    }
    return processException(response, code, message);
  }

  private Exception processException(Response response, String code, String message) {
    var type = AcmeErrorType.offCode(response.status());
    var text = message.isBlank() ? type.getDescription() : message;
    var error = ApiError.createApiError(text, response.status(), code);
    if (response.status() >= 500) {
      return new IntegrationRetryableException(error, type, response.status(), message);
    }
    return new IntegrationException(error, type, response.status(), message);
  }
}
```

`readBody` is a small helper of the partner base package, not of the decoder. Rules:

- Read the raw body once and pass the partner message along **complete**, only sanitized and cut: it can carry secrets or payer data. Do not pick fields out of it for the message.
- Parse the body only to get the partner `code`. The path to it hides inside `firstCode()`, so the decoder has no chain of getters.
- A parse failure only logs: the message is already the raw body.
- Every exception carries an `ApiError` with the partner `code`, and the partner ones are `IntegrationException`: the standard in [`java-errors`](../../../stacks/java-errors.md).

## Step 4 — ErrorType enum (status code mapping)

`payments/dataprovider/integration/acme/payments/v1/exception/AcmeErrorType.java`:

```java
@Getter
@RequiredArgsConstructor
public enum AcmeErrorType implements IntegrationErrorType {
  // 4xx
  BAD_REQUEST("Invalid request", 400),
  UNAUTHORIZED("Credential refused by the partner", 401),
  NOT_FOUND("Not found at the partner", 404),
  CONFLICT("Conflict at the partner", 409),
  UNPROCESSABLE_ENTITY("Refused by the partner", 422),

  UNMAPPED("Unmapped partner error", 424),

  // 5xx
  INTERNAL_SERVER_ERROR("Partner error", 500),
  BAD_GATEWAY("Partner gateway error", 502),
  SERVICE_UNAVAILABLE("Partner unavailable", 503),
  GATEWAY_TIMEOUT("Partner timeout", 504);

  private final String description;
  private final int code;

  public static AcmeErrorType offCode(int status) {
    return Arrays.stream(values())
        .filter(type -> type.code == status)
        .findFirst()
        .orElse(INTERNAL_SERVER_ERROR);
  }
}
```

This is the base: add the statuses the partner documents. It only groups by status, with a fallback for what is not mapped, and carries no flag: retry is decided by the status in the decoder (5xx). Keep the values separated by the `// 4xx` and `// 5xx` comments. The business meaning is decided by a private method of the `core` service, by the partner `code` first and by status only as fallback.

## Step 5 — Exceptions, ApiError and retry

**The rule: the partner's error is passed on, and a failure that is not ours is answered `424 Failed Dependency`, never 500.** Our 5xx metrics then mean only our own bugs; 424 means the dependency failed; a 4xx means the request or the business rule.

| What happened | We answer | Body |
|---------------|-----------|------|
| Partner 4xx | the same status | partner code and message |
| Partner 5xx, timeout or connection failure, after our retries | 424 | partner code and message, or `PARTNER_UNAVAILABLE` |
| Bug of ours | 500 | generic message and `error_id` |

Every failure reaches the caller in the same body, `ApiError`: `status` (not serialized), `code` (the partner code), `description` (the sanitized message) and, for field problems, `errors`.

Two classes in `common/exception/` cover everything: `ApiException`, the base of every exception of ours, and `IntegrationException`, an external error. **No exception class per partner**: the partner `code` and message are already in the `ApiError`.

`common/exception/ApiException.java`:

```java
@Getter
public class ApiException extends RuntimeException {

  private final ApiError error;

  public ApiException(ApiError error) {
    super(error.getDescription());
    this.error = error;
  }
}
```

`common/exception/IntegrationException.java`:

```java
@Getter
public class IntegrationException extends ApiException {

  private final IntegrationErrorType errorType;
  private final int statusCode;
  private final String response;

  public IntegrationException(
      ApiError error, IntegrationErrorType errorType, int statusCode, String response) {
    super(error);
    this.errorType = errorType;
    this.statusCode = statusCode;
    this.response = response;
  }
}
```

`common/exception/IntegrationErrorType.java`:

```java
public interface IntegrationErrorType {

  String getDescription();

  int getCode();
}
```

One handler reads the `ApiError` of any of them, in the API's `@RestControllerAdvice`:

`common/api/ApiExceptionHandler.java`:

```java
@ExceptionHandler(ApiException.class)
public ResponseEntity<ApiError> handle(ApiException exception) {
  var error = exception.getError();
  log.warn("[ApiExceptionHandler][handle] Request failed: status {}, code {}",
      error.getStatus(), error.getCode());
  return ResponseEntity.status(error.getStatus()).body(error);
}
```

The exception only carries what the partner said; the service decides what our API answers. The `ApiError` class and the handler: [`java-errors`](../../../stacks/java-errors.md).

A timeout or a connection failure does not pass through the decoder: Feign throws `RetryableException`, and the gateway turns it into our exception.

`payments/dataprovider/integration/acme/AcmePaymentGatewayImpl.java`:

```java
try {
  var request = AcmeCreateChargeRequest.from(operation);
  return client.createCharge(operation.getIdempotencyKey(), request).toResult();
} catch (RetryableException exception) {
  throw new IntegrationRetryableException(
      ApiError.createApiError("The partner did not answer", 504, "PARTNER_UNAVAILABLE"),
      AcmeErrorType.GATEWAY_TIMEOUT,
      504,
      null);
}
```

### Error responses

Refusal of the partner, passed on. `422`:

```json
{ "code": "card_declined", "description": "The card was declined" }
```

Partner answered 500. We answer `424`:

```json
{ "code": "internal_error", "description": "Partner error" }
```

Partner did not answer. We answer `424`:

```json
{ "code": "PARTNER_UNAVAILABLE", "description": "The partner did not answer" }
```

Invalid request to our API. `400`:

```json
{
  "code": "400",
  "description": "Invalid request",
  "errors": [{ "field": "amount", "message": "must be greater than 0" }]
}
```

Our own bug. `500`:

```json
{
  "code": "500",
  "description": "Unexpected error. Try again later.",
  "errors": [{ "field": "error_id", "message": "9f1c2b7e-0000-0000-0000-000000000000" }]
}
```

| Status | Exception | Retryable |
|--------|-----------|-----------|
| 5xx, timeout | `IntegrationRetryableException` with the status | yes |
| everything else | `IntegrationException` with the partner status and code | no |

- Nothing new to register: the handler of `ApiException` already covers them, so no partner failure reaches the caller as a generic 500.
- The `core` service that catches the exception sees the real partner status and decides: a read may repeat; a mutation queries the partner first. Idempotency keys of mutations are derived from your own ids, never forwarded from the caller.

### Retry, idempotency and transaction

| Operation | On timeout or 5xx |
|-----------|-------------------|
| Read | may repeat, with backoff and a limit |
| Mutation with an idempotency key | repeat with the same key |
| Mutation without one | query the partner for the result before doing anything |

- A timeout means "unknown", not "failed". Model a pending state and reconcile.
- Derive idempotency keys from your own identifiers; do not forward the caller's.
- Do not hold a database transaction or row lock across the call. Persist the intention, commit, call, persist the result.

```
save attempt as PENDING  ->  commit
call partner             ->  success: mark CONFIRMED
                             refused: mark FAILED with code
                             unknown: stays PENDING, reconciliation job queries it
```

### Retry

Preferred: **the Spring annotation on the gateway method**, retrying only our retryable exception, three attempts in total. The service `catch` runs after the last one.

`payments/dataprovider/integration/acme/AcmePaymentGatewayImpl.java`:

```java
@Override
@Retryable(
    retryFor = IntegrationRetryableException.class,
    maxAttempts = 3,
    backoff = @Backoff(delay = 500, multiplier = 2))
public ChargeResult charge(ChargeCreate operation) {
```

- Needs `spring-retry`, the AOP starter and `@EnableRetry`. Without `@Recover`, the last exception reaches the service as it is.
- The annotation works through the Spring proxy: a call from inside the same class is not retried.
- A mutation is retried only with an idempotency key, the same one in all attempts.
- On Spring Framework 7 the annotation is in the core: `@Retryable(includes = IntegrationRetryableException.class, maxRetries = 2, delay = 500)` with `@EnableResilientMethods`.

Option: the Feign `Retryer` in the config, `new Retryer.Default(500, 1000, 3)` instead of `NEVER_RETRY`. It retries only Feign's `RetryableException` (timeout and connection), not the 5xx our decoder turns into our exception. **Use one of the two, never both**: they multiply.

### Consuming it in the service

Who consumes what:

```text
payments/core/service/PaymentService                               business rule
  -> payments/dataprovider/gateway/payment/PaymentProviderGateway  interface, core types only
       implemented by
     payments/dataprovider/integration/acme/AcmePaymentGatewayImpl
  -> .../acme/payments/v1/client/AcmePaymentsFeignClient           HTTP
```

Only the gateway implementation consumes the client. The service never imports it.

The service calls the **gateway**, never the Feign client, and catches **our** exceptions, never `FeignException`. That is why these exceptions live in `common/exception/`: the core sees them without importing the integration.

`common/exception/IntegrationRetryableException.java`:

```java
public class IntegrationRetryableException extends IntegrationException {

  public IntegrationRetryableException(
      ApiError error, IntegrationErrorType errorType, int statusCode, String response) {
    super(error, errorType, statusCode, response);
  }
}
```

The gateway implementation, in `dataprovider/integration/<partner>/`:

`payments/dataprovider/integration/acme/AcmePaymentGatewayImpl.java` (consumes the Feign client):

```java
@Slf4j
@Component
@RequiredArgsConstructor
public class AcmePaymentGatewayImpl implements PaymentProviderGateway {

  private final AcmePaymentsFeignClient client;

  @Override
  public ChargeResult charge(ChargeCreate operation) {
    try {
      var request = AcmeCreateChargeRequest.from(operation);
      return client.createCharge(operation.getIdempotencyKey(), request).toResult();
    } catch (RetryableException exception) {
      throw new IntegrationRetryableException(
          ApiError.createApiError("The partner did not answer", 504, "PARTNER_UNAVAILABLE"),
          AcmeErrorType.GATEWAY_TIMEOUT,
          504,
          null);
    } catch (FeignException exception) {
      // unmapped error: it did not pass through the decoder. No retry.
      var body = ErrorSanitizer.sanitize(exception.contentUTF8(), 500);
      log.error("[AcmePaymentGatewayImpl][charge] Unmapped partner error, status {}: {}",
          exception.status(), body);
      throw new IntegrationException(
          ApiError.createApiError(body, 424, "UNMAPPED_PARTNER_ERROR"),
          AcmeErrorType.UNMAPPED,
          424,
          body);
    }
  }
}
```
Not every failure reaches the decoder, so the gateway, the class that calls the client, handles the rest:

| Failure | Passes the decoder | Handled in |
|---------|--------------------|------------|
| Partner answered 4xx or 5xx | yes | `ErrorDecoder` |
| Timeout, connection refused, DNS (`RetryableException`) | no | gateway, first `catch` |
| Body that cannot be read or written (`DecodeException`, `EncodeException`, other `FeignException`) | no | gateway, second `catch` |

The order matters: `RetryableException` is a `FeignException`.


The gateway only calls. The conversion lives in the DTOs: the request is built from the operation, the response turns into our model, and the partner status carries ours.

`payments/dataprovider/integration/acme/payments/v1/request/create/AcmeCreateChargeRequest.java`:

```java
@Getter
@Builder
@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public class AcmeCreateChargeRequest {

  private final Long amount;

  public static AcmeCreateChargeRequest from(ChargeCreate operation) {
    return AcmeCreateChargeRequest.builder()
        .amount(operation.getAmount())
        .build();
  }
}
```

`payments/dataprovider/integration/acme/payments/v1/response/create/AcmeCreateChargeResponse.java`:

```java
@Getter
@Setter
@NoArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public class AcmeCreateChargeResponse {

  private String id;
  private AcmeChargeStatus status;

  public ChargeResult toResult() {
    return ChargeResult.builder()
        .id(id)
        .status(status.getChargeStatus())
        .build();
  }
}
```

`payments/dataprovider/integration/acme/payments/v1/response/create/AcmeChargeStatus.java`:

```java
@Getter
@RequiredArgsConstructor
public enum AcmeChargeStatus {
  @JsonProperty("approved")
  APPROVED("Approved by the partner", ChargeStatus.APPROVED),
  @JsonProperty("pending")
  PENDING("Waiting at the partner", ChargeStatus.PENDING);

  private final String description;
  private final ChargeStatus chargeStatus;
}
```

The errors the partner answers already arrive as `IntegrationException`, built by the decoder; the gateway only adds the timeout and the connection failure. The service:

`payments/core/service/PaymentService.java` (business rule, consumes the gateway):

```java
@Slf4j
@Service
@RequiredArgsConstructor
public class PaymentService {

  private final PaymentProviderGateway paymentProviderGateway;
  private final PaymentPersistenceGateway paymentPersistenceGateway;

  public Payment charge(ChargeCreate operation) {
    var payment = paymentPersistenceGateway.save(Payment.pending(operation));
    try {
      var result = paymentProviderGateway.charge(operation);
      if (result.isApproved()) {
        payment.confirm(result.getId());
      }
      return paymentPersistenceGateway.save(payment);
    } catch (IntegrationRetryableException exception) {
      // timeout or 5xx: we do not know if the partner charged
      // keep the payment PENDING; the reconciliation job queries the partner
      // never charge again without the same idempotency key
      log.error("[PaymentService][charge] Maximum attempts reached, payment {} left pending. Partner answered {}: {}",
          payment.getId(), exception.getStatusCode(), exception.getResponse(), exception);
      throw new PaymentException(ApiError.createApiError(
          exception.getError().getDescription(), 424, exception.getError().getCode()));
    } catch (IntegrationException exception) {
      // business rules: examples, keep the ones that apply to this integration
      var status = switch (exception.getStatusCode()) {
        case 400 -> {
          // we sent something invalid: our mapping is wrong, alert the team
          log.error("[PaymentService][charge] Invalid request, payment {}: {}",
              payment.getId(), exception.getResponse());
          payment.fail(exception.getError().getCode());
          yield 424;
        }
        case 401, 403 -> {
          // our credential was refused: the caller can do nothing; alert, mark the connection broken
          log.error("[PaymentService][charge] Credential refused, payment {}: {}",
              payment.getId(), exception.getResponse());
          yield 424;
        }
        case 409 -> {
          // already charged with this key: do not fail it; query the partner and confirm
          yield 409;
        }
        case 422 -> {
          // business refusal (card declined, no balance): fail it and tell the caller why
          payment.fail(exception.getError().getCode());
          yield 422;
        }
        case 429 -> {
          // rate limit: nothing was charged; leave it pending for a later attempt
          yield 424;
        }
        // unmapped (424): do not fail the payment, we may not know what happened
        default -> exception.getStatusCode();
      };
      paymentPersistenceGateway.save(payment);
      throw new PaymentException(ApiError.createApiError(
          exception.getError().getDescription(), status, exception.getError().getCode()));
    }
  }
}
```

- The order of the `catch` matters: the retryable one first.
- What our API answers is a business rule, so it lives in the service, never inside the exception. Every service that calls a gateway translates it: uncaught, the partner status would go out as ours.
- No `@Transactional` on this method: no transaction stays open during the call.

Not every caller is an API. A job or listener has no response to build: it catches the same exception, logs what the partner said and decides what to do, one item at a time.

`payments/entrypoint/job/ReconcilePaymentsJob.java`:

```java
} catch (IntegrationException exception) {
  log.warn("[ReconcilePaymentsJob][reconcile] Payment {} failed: {} {} {}", payment.getId(),
      exception.getErrorType(), exception.getStatusCode(), exception.getResponse());
}
```

## Step 6 — DTOs

- Body of a route: route name plus `Request`, `Response` or `Payload`.
- Parts of a body: body name plus part name plus `Part`, so request and response parts never collide. Parts shared by two routes go in `common/`.
- One request and one response per route, never shared.
- Every DTO has `@JsonInclude(JsonInclude.Include.NON_NULL)` and `@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)`; a response also has `@JsonIgnoreProperties(ignoreUnknown = true)`. Another casing only when the partner documents it.
- No field for a secret or personal data the code does not need.
- The error DTO lives in `exception/` and exposes `firstCode()`, with only the fields needed to find it.

## Core and data provider: who talks to whom

**A partner is not a domain.** It is an external integration. Nothing named after a partner goes in `core/domain` (no `core/domain/mercadopago`, no partner status as a domain enum). `core/domain` holds our concepts (payment, refund, charge), which exist with any partner or with none.

What crosses from the integration into the core is a **model**: ours, named by the capability, carrying only what the core needs.

```text
core/
  domain/payment/                      our concept, knows no partner
  operation/create/                    ChargeCreate: what was asked
  model/payment/v1/                    ChargeResult: what the core receives back, with its methods
  model/payment/v2/                    mirrors the integration v2
  service/                             uses the gateway and the model
dataprovider/
  gateway/payment/                     PaymentProviderGateway: speaks only core types
  integration/
    <partner>/
      <partner>PaymentGatewayImpl      partner response -> core model
      <api>/v1/                        client, config, exception, request, response
      <api>/v2/                        a new version of the partner API lives beside v1
```

| Direction | What goes through | Never |
|-----------|-------------------|-------|
| core -> data provider | our operation or domain, as arguments of the gateway | a partner request DTO built in the core |
| data provider -> core | a core model, mapped inside the integration | a partner response DTO, a partner status, a partner error |
| errors | our exception with `ApiError` | a Feign exception reaching the core |

`payments/dataprovider/gateway/payment/PaymentProviderGateway.java`:

```java
public interface PaymentProviderGateway {

  ChargeResult charge(ChargeCreate operation);
}
```

`payments/dataprovider/integration/acme/AcmePaymentGatewayImpl.java`:

```java
public ChargeResult charge(ChargeCreate operation) {
  var request = AcmeCreateChargeRequest.from(operation);
  return client.createCharge(operation.getIdempotencyKey(), request).toResult();
}
```

`ChargeCreate` is an operation (what was asked, in `core/operation/create/`) and `ChargeResult` is a model (what comes back). The conversion is in the DTOs (`AcmeCreateChargeRequest.from(operation)`, `response.toResult()`), inside the integration, the only place that knows the partner. There is no mapper class and no conversion method in the gateway.

### Versions

The model is versioned **like the integration**: `integration/<partner>/<api>/v1/` returns `core/model/<capability>/v1/`, and v2 returns `v2/`. Copying a folder to start a version is expected: each version is delimited and can change without touching the other. v1 stays, on both sides, until nothing calls it. The gateway and the service gain the v2 operation beside v1.

### The model has behaviour

Its enum, like every enum, has a description:

`payments/core/model/payment/v1/ChargeStatus.java`:

```java
@Getter
@RequiredArgsConstructor
public enum ChargeStatus {
  PENDING("Waiting for the partner"),
  APPROVED("Approved by the partner");

  private final String description;
}
```

The DTO in `dataprovider` is only the shape of the partner's answer. The model is ours and may carry methods and rules about its own data, so the service does not repeat `if`s on it.

`payments/core/model/payment/v1/ChargeResult.java`:

```java
@Getter
@Builder
public class ChargeResult {

  private final String id;
  private final ChargeStatus status;

  public boolean isPending() {
    return status == ChargeStatus.PENDING;
  }

  public boolean isApproved() {
    return status == ChargeStatus.APPROVED;
  }
}
```

Rules that change our own concept (what happens to the payment) stay in `core/domain`. A model imports no partner DTO, no database entity and no client.

| Piece | Does | Does not |
|-------|------|----------|
| Client | HTTP declaration | decide anything |
| Gateway in `dataprovider` | call, map to the core model, translate HTTP errors | hold rules |
| Core service | what to send, what a status means, capabilities, token renewal | import client or partner DTOs |

With several partners for one capability, all implement the same gateway and are reached through a registry by provider, so adding one touches no rule.

## Incoming webhooks

| Step | Rule |
|------|------|
| Authenticate | verify the signature over the raw body, with a time window |
| Deduplicate | unique constraint on partner event id |
| Acknowledge | store and answer fast; process asynchronously |
| Order | do not assume it; query the current state when order matters |
| Failure | keep the event for reprocessing, with attempt count |

The webhook route is a listed public route.

## Publishing events reliably

When a change and a message must both happen, write the message to an outbox table in the same transaction and deliver it from a job, marking delivery. Consumers accept duplicates.

## Step 7 — Tests and quality gate

The `ErrorDecoder` and the Feign exception classes get no tests and are left out of coverage: configuration in [`testing`](../../../references/back/testing.md#left-out-of-coverage).

What is tested:

- Service: the rule of each branch of the `catch`, with the gateway mocked.
- DTOs: serialized names, no nulls, fixture from the partner docs, secret fields absent.
- Wiring: for each `contextId`, ask `FeignClientFactory` and check decoder, timeouts and `Retryer.NEVER_RETRY`.
- No test calls the real partner.

## Step 8 — Spec

Update the partner spec (call, request, response, error table) and mark unconfirmed fields, with the skill [`write-spec`](../../shared/write-spec/SKILL.md).

## Common mistakes

| Mistake | Fix |
|---------|-----|
| One global client configuration | one per client, not globally scanned |
| Treating timeout as failure and recharging | query before repeating |
| Logging the full body | log method, path, status, partner code |
| Partner status enum used across the code | translate at the boundary |
| Calling the partner inside a transaction | persist, commit, then call |

## Checklist

- [ ] Partner 5xx and timeout answer 424, never 500
- [ ] Nothing named after the partner in `core/domain`; the core receives only its own models
- [ ] The partner API version is a folder; a new version does not change the core
- [ ] Partner mapped: routes and status table
- [ ] Decoder with `decode` and `processException` only
- [ ] Every status ends in an exception of ours with `ApiError`; no generic exception
- [ ] Errors are `IntegrationException`; no new exception class per partner
- [ ] One config per client, typed timeouts, one retry mechanism, body never logged
- [ ] One request and response per route; no secret fields
- [ ] Decoder and Feign exceptions excluded from coverage
- [ ] Tests green; nothing calls the real partner
