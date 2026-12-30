# Custom annotations

Read it when the same validation appears in a second request, or a set of annotations is always repeated together. Specification: [Jakarta Validation](https://jakarta.ee/specifications/bean-validation/).

> **Example, not the project.** Paths say where each piece goes; search for an existing annotation before creating one.

**Where it goes:** `common/validation/`, one annotation and one validator per rule. A rule that needs the database or a partner is not an annotation: it belongs to the service.

Hibernate Validator ships `@CPF` and `@CNPJ` (`org.hibernate.validator.constraints.br`). Use them if the project has it **and** its version accepts the alphanumeric CNPJ (issued since July 2026); otherwise write your own, as below.

## Annotation and validator

`common/validation/Cpf.java`:

```java
@Documented
@Constraint(validatedBy = CpfValidator.class)
@Target({ElementType.FIELD, ElementType.PARAMETER, ElementType.ANNOTATION_TYPE})
@Retention(RetentionPolicy.RUNTIME)
public @interface Cpf {

  String message() default "Invalid CPF";

  Class<?>[] groups() default {};

  Class<? extends Payload>[] payload() default {};
}
```

`message`, `groups` and `payload` are required by the specification.

`common/validation/CpfValidator.java`:

```java
public class CpfValidator implements ConstraintValidator<Cpf, String> {

  @Override
  public boolean isValid(String value, ConstraintValidatorContext context) {
    if (value == null || value.isBlank()) {
      return true;
    }
    var document = value.replaceAll("[./-]", "");
    return document.matches("\\d{11}")
        && document.chars().distinct().count() > 1
        && CheckDigits.matches(document, 9, 11);
  }
}
```

Empty is valid here: `@NotBlank` says whether the field is required.

`common/validation/Cnpj.java`:

```java
@Documented
@Constraint(validatedBy = CnpjValidator.class)
@Target({ElementType.FIELD, ElementType.PARAMETER, ElementType.ANNOTATION_TYPE})
@Retention(RetentionPolicy.RUNTIME)
public @interface Cnpj {

  String message() default "Invalid CNPJ";

  Class<?>[] groups() default {};

  Class<? extends Payload>[] payload() default {};
}
```

`common/validation/CnpjValidator.java`:

```java
public class CnpjValidator implements ConstraintValidator<Cnpj, String> {

  @Override
  public boolean isValid(String value, ConstraintValidatorContext context) {
    if (value == null || value.isBlank()) {
      return true;
    }
    var document = value.replaceAll("[./-]", "").toUpperCase(Locale.ROOT);
    return document.matches("[0-9A-Z]{12}\\d{2}")
        && document.chars().distinct().count() > 1
        && CheckDigits.matches(document, 12, 9);
  }
}
```

`common/validation/CheckDigits.java`:

```java
@NoArgsConstructor(access = AccessLevel.PRIVATE)
public final class CheckDigits {

  /** Modulo 11 of both documents. A letter is worth its ASCII code minus 48. */
  public static boolean matches(String document, int baseLength, int maxWeight) {
    for (var length = baseLength; length < baseLength + 2; length++) {
      var sum = 0;
      var weight = 2;
      for (var index = length - 1; index >= 0; index--) {
        sum += (document.charAt(index) - '0') * weight;
        weight = weight == maxWeight ? 2 : weight + 1;
      }
      var digit = sum % 11 < 2 ? 0 : 11 - sum % 11;
      if (digit != document.charAt(length) - '0') {
        return false;
      }
    }
    return true;
  }
}
```

## Using it

`customers/entrypoint/payload/external/request/CreateCustomerRequest.java`:

```java
@Getter
@NoArgsConstructor
public class CreateCustomerRequest {

  @NotBlank
  @Cpf
  private String document;

  @Cnpj
  private String companyDocument;
}
```

The controller receives it with `@Valid`; the exception handler turns the failures into the [API error](../../stacks/java-errors.md), one entry per field.

## Annotation made of annotations

When the same group repeats, name it once. No validator needed.

`common/validation/RequiredCpf.java`:

```java
@Documented
@NotBlank
@Cpf
@ReportAsSingleViolation
@Constraint(validatedBy = {})
@Target({ElementType.FIELD, ElementType.PARAMETER, ElementType.ANNOTATION_TYPE})
@Retention(RetentionPolicy.RUNTIME)
public @interface RequiredCpf {

  String message() default "Enter a valid CPF";

  Class<?>[] groups() default {};

  Class<? extends Payload>[] payload() default {};
}
```

## Tests

One test per validator: valid with and without mask, wrong check digit, repeated characters, empty, and for CNPJ an alphanumeric one.
