# Stack: Java and Spring

Only what is specific to Java and Spring. General rules: [`references/back/`](../references/back/layers.md). Versions, database and exact commands are the project's, declared in `AGENTS.md`. Where this file and the code disagree, follow the code.

## Commands (Maven)

```bash
./mvnw compile -q
./mvnw generate-sources
./mvnw test -Dtest=ClassTest -q
./mvnw test -Dtest=ClassTest#methodName
./mvnw test -Dtest='com.acme.architecture.**' -q
./mvnw test
```

One test JVM at a time; keep the surefire heap limit and do not raise the fork count.

## Types

- **Local variables with `var`**: `var payment = ...`, not `Payment payment = ...`. Fields, parameters and returns keep the type.
- One top-level class per file; data carriers are built with builders, not positional constructors.
- **Lombok** on every class: `@Getter` and `@Builder` for data, `@RequiredArgsConstructor` for injection, `@Slf4j` for logs. No hand-written getter or injection constructor. No `@Data` on entities.
- **Every enum has a `description`**, in `private final String description`, with `@Getter` and `@RequiredArgsConstructor`. Other data of a value (code, flag) are more final fields, never a `switch` elsewhere:

```java
@Getter
@RequiredArgsConstructor
public enum OrderStatus {
  OPEN("Open"),
  CANCELLED("Cancelled");

  private final String description;
}
```

- **No Mapper class and no MapStruct.** Conversion is an encapsulated method: `toOperation`, `from`, `toDomain`, `toResult`: the partner request has `from(operation)` and the response `toResult()`. Use a factory when building takes several parts.
- **No `record` and no nested class in `src/main/java`: plain classes only.** An internal detail becomes a package-private top-level file. Check:

```bash
rg -n '^\s*(public |private |protected )?(static )?(final )?record |public static class ' src/main/java
```

- JUnit `@Nested` classes in tests are fine either way.

## Code style

Baseline: Google Java Style, overridden by `.editorconfig` and by what the codebase does consistently (commonly 4 spaces and 120 columns).

**Chains.** A builder, stream or fluent chain fits on one line or breaks one call per line. Break when it exceeds the line limit or passes about four calls.

```java
var scope = ActionScope.builder().companyId(companyId).path(path).build();

var page = orderGateway.search(
    OrderSearchQuery.builder()
        .companyId(companyId)
        .branchIds(branchIds)
        .statuses(statuses)
        .search(search)
        .pageSize(pageSize)
        .build());
```

Two exceptions: a short pipeline of two or three calls wrapped only for length, and a DSL header that reads as one clause (`.on(SUBMITTED).to(PENDING).primary()`).

**Imports.** No wildcards, no fully qualified names in bodies, static imports in their own block.

**Control flow.** K&R braces; braces on every multi-line `if` and `for`. Follow the project on one-line guard clauses.

**Nulls.** One style across the module (`Objects.isNull`/`nonNull` statically imported, or `==`); apply to touched files.

**Loops.** `for` when each item has its own `try/catch` and counters, when the index is part of the result or when order of effects matters; otherwise a stream with named steps.

**Time.** Follow the project: direct `now()` or an injected `Clock`. Inject it where deadlines must be tested.

**Names.** Fields named after their type in full (`orderPersistenceGateway`), no abbreviations. Verb table in [`layers`](../references/back/layers.md#method-names).

## Logs

Every message starts with `[Class][method]`. Levels, masking, correlation id and metrics: [logs and observability](../references/back/logging-and-observability.md).

## Web

- `@RestController` only converts and delegates.
- Request types use Bean Validation and `@Valid`; responses have a static `from(...)`.
- Name every `@RequestParam` and `@PathVariable` explicitly.
- Every request and response DTO has `@JsonInclude(JsonInclude.Include.NON_NULL)` and `@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)`, unless the project or partner declares another casing.
- Document with `@Tag` on the class and `@Operation`, `@ApiResponses`, `@Parameter` on methods, if the project uses SpringDoc.
- Errors in one `@RestControllerAdvice`:

```java
@ExceptionHandler(ApiException.class)
public ResponseEntity<ApiError> handle(ApiException exception) {
    var error = exception.getError();
    return ResponseEntity.status(error.getStatus()).body(error);
}
```

## Persistence

```java
@Entity
@Table(name = "orders")
public class OrderEntity {
    @Id
    private String id;

    @Column(name = "company_id", nullable = false, updatable = false)
    private String companyId;

    @Version
    private Integer version;

    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderLineEntity> lines = new ArrayList<>();

    @PrePersist
    void prePersist() {
        if (id == null) {
            id = UuidCreator.getTimeOrderedEpoch().toString();
        }
    }

    public Order toDomain() { ... }

    public void updateFromDomain(Order order) { ... }
}
```

(UUID v7 through `uuid-creator`; use the project's id strategy.)

- Relationships `LAZY`; cascade and `orphanRemoval` only for composition.
- Update the managed entity; rebuilding it can recreate children or lose the version.
- `@Builder.Default` is not applied by constructors.
- `@Transactional` on the service or use case that owns the change, not on controllers. Self-invocation skips the proxy. Checked exceptions do not roll back unless declared.
- Avoid N+1 in listings: fetch join, entity graph or a projection.
- Regenerate QueryDSL types after changing entities. Build optional filters as a predicate list.
- JSON columns: `@JdbcTypeCode(SqlTypes.JSON)` with a typed reader.
- Migrations with Flyway or Liquibase. An H2 schema generated from entities does not validate them; use the real engine (Testcontainers) for constraints, locks and native SQL.

## Architecture tests

```java
@AnalyzeClasses(packages = "com.acme", importOptions = ImportOption.DoNotIncludeTests.class)
class LayerArchitectureTest {
    @ArchTest
    static final ArchRule controllersDoNotUseDataAccess = noClasses()
        .that().resideInAPackage("..entrypoint.controller..")
        .should().dependOnClassesThat().haveSimpleNameEndingWith("PersistenceGateway");

    @ArchTest
    static final ArchRule scheduledOnlyInJobs = methods()
        .that().areAnnotatedWith(Scheduled.class)
        .should().beDeclaredInClassesThat().resideInAPackage("..entrypoint.job..");
}
```

Also worth encoding: module isolation, operation suffixes, named query parameters, context annotations only in test bases.

## Tests

- JUnit 5 and Mockito for unit tests.
- Spring tests extend shared bases; no `@SpringBootTest`, `@MockitoBean`, `@Import` or `@TestPropertySource` in individual classes without approval. Each distinct set starts another context.
- One shared database container per run; a test owns its data.

Strategy: [`testing`](../references/back/testing.md).

## Partner clients (OpenFeign)

The full standard (layout, config, error decoder, error types, DTOs, tests) is in the skill [`new-feign-integration`](../skills/back/new-feign-integration/SKILL.md). The error body and exceptions of the whole API are in [`java-errors`](java-errors.md).
