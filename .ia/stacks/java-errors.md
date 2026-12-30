# Java error standard: `ApiError`

One error body for the whole API, carried by a dedicated exception and written by one exception handler. Rules on which status to use: [`authorization-and-errors`](../references/back/authorization-and-errors.md).

```json
{
  "code": "400",
  "description": "Invalid request",
  "errors": [
    {
      "field": "due_date",
      "message": "Use the format yyyy-MM-dd"
    }
  ]
}
```

## The body

`status` travels with the exception and is not serialized: it is already the HTTP status.

```java
@Getter
@AllArgsConstructor(access = AccessLevel.PRIVATE)
@JsonInclude(JsonInclude.Include.NON_NULL)
public class ApiError {

  @JsonIgnore
  private final int status;

  private final String code;
  private final String description;
  private final List<ErrorDetail> errors;

  public static ApiError createApiError(String description, int status) {
    return new ApiError(status, String.valueOf(status), description, null);
  }

  public static ApiError createApiError(String description, int status, String code) {
    return new ApiError(status, code, description, null);
  }

  public static ApiError createApiError(String description, int status, List<ErrorDetail> errors) {
    return new ApiError(status, String.valueOf(status), description, errors);
  }
}
```

```java
@Getter
@AllArgsConstructor
public class ErrorDetail {

  private final String field;
  private final String message;
}
```

## The exceptions

Every exception of ours extends `ApiException`, which carries the `ApiError` the handler writes. Never `IllegalArgumentException` or `IllegalStateException` for a business or partner error.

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

```java
public interface IntegrationErrorType {

  String getDescription();

  int getCode();
}
```

A module has its own business exception, and it extends the base:

```java
public class OrderException extends ApiException {

  public OrderException(ApiError error) {
    super(error);
  }
}
```

```java
throw new OrderException(ApiError.createApiError("Order already cancelled", 409));
```

An integration does not create a class per partner: it throws `IntegrationException`, or `IntegrationRetryableException` when the result is unknown. The partner's code (for example `invalid_grant`) goes in `code`. The raw body is not stored: it may hold secrets.

## The handler

A single `@RestControllerAdvice`, with one handler for `ApiException`. A new exception needs no handler as long as it extends the base; one that does not falls into the fallback and the caller receives a generic 500.

```java
@RestControllerAdvice
@Slf4j
public class ApiExceptionHandler {

  @ExceptionHandler(ApiException.class)
  public ResponseEntity<ApiError> handle(ApiException exception) {
    var error = exception.getError();
    log.warn("[ApiExceptionHandler][handle] Request failed: status {}, code {}",
        error.getStatus(), error.getCode());
    return ResponseEntity.status(error.getStatus()).body(error);
  }

  @ExceptionHandler(Exception.class)
  public ResponseEntity<ApiError> handleUnexpected(Exception exception) {
    var errorId = UUID.randomUUID().toString();
    log.error("[ApiExceptionHandler][handleUnexpected] Unexpected error {}", errorId, exception);
    var detail = new ErrorDetail("error_id", errorId);
    return respond(ApiError.createApiError("Unexpected error. Try again later.", 500, List.of(detail)));
  }

  private ResponseEntity<ApiError> respond(ApiError error) {
    return ResponseEntity.status(error.getStatus()).body(error);
  }
}
```

A partner failure that is not ours answers 424, never 500: the service translates it into the `ApiError`. Rule and examples: skill [`new-feign-integration`](../skills/back/new-feign-integration/SKILL.md).

Also handle, in the same advice, the framework's validation and parsing errors, filling `errors` with one entry per field. Never echo the received body in a log or message: it may contain a password.
