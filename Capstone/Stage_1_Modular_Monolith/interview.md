# Stage 1 · Interview checkpoints

Practise each answer aloud, then open the explanation. The examples use our [product schemas](app/schemas/products.py) and [unit tests](tests/unit/test_product_schemas.py).

## 🧪 Unit testing with pytest

### 1. If a test already passes, why add another assertion?

<details>
<summary>Show answer and a regression example</summary>

A passing test tells me that the conditions I checked held for that input. I add an assertion when it protects a separate requirement.

Our API represents prices in whole paise. We care about both the amount and its type.

```python
assert product.price_minor == 45000
assert type(product.price_minor) is int
```

Suppose someone changes the schema to use `float`. Python considers `45000.0 == 45000` true, so the first assertion still passes. The second catches the change.

**Follow-up:** Does this prove that the schema rejects a client sending `"45000"`? No. That needs a separate test with a string as input. The current test checks the output for a valid integer.

</details>

### 2. How do `type(value) is int` and `isinstance(value, int)` differ?

<details>
<summary>Show answer and predict the results</summary>

`type(value) is int` checks the exact type. `isinstance(value, int)` also accepts subclasses of `int`. In Python, `bool` is a subclass of `int`.

| Value | `type(value) is int` | `isinstance(value, int)` |
|---|---|---|
| `45000` | True | True |
| `45000.0` | False | False |
| `True` | False | True |

Either check catches a float. Use the exact check when the contract requires a built-in integer. Use `isinstance` when subclasses are valid too.

</details>

### 3. How can pytest run a test without `import pytest`?

<details>
<summary>Show answer and try it locally</summary>

The command starts pytest. It discovers test files and calls the test functions. Python already provides the `assert` statement, so a test using plain assertions can run without importing pytest.

From the Stage 1 directory, run this command after removing the unused import locally.

```bash
uv run python -m pytest tests/unit/test_product_schemas.py -v
```

Import pytest when the test uses its API, such as `pytest.raises` or `@pytest.mark.parametrize`.

```python
import pytest
from pydantic import ValidationError

from app.schemas.products import ProductCreate


def test_product_create_rejects_zero_price():
    with pytest.raises(ValidationError) as exc:
        ProductCreate(name="Laptop", sku="LAP-001", price_minor=0)

    assert exc.value.errors()[0]["loc"] == ("price_minor",)
```

The last assertion checks which field failed. Otherwise, an unrelated invalid field could make the test pass for the wrong reason.

</details>

## 📦 Product schemas and validation

### 4. Why inherit from Pydantic’s `BaseModel` when Python already has type annotations?

<details>
<summary>Show answer</summary>

Python records annotations but does not enforce them automatically. Pydantic uses them to validate input when we construct a model and raises `ValidationError` for invalid data.

In `price_minor: int = Field(gt=0, strict=True)`, the type specifies an integer, `gt=0` requires a positive value, and strict mode rejects inputs such as `"45000"`, `45000.0` and `True`.

</details>

### 5. Why keep separate request and response schemas?

<details>
<summary>Show answer</summary>

The client supplies the name, SKU and price. The server assigns the ID. Separate schemas let us reject a client-supplied ID in `ProductCreate` and require one in `ProductResponse`. They also let us change what the API returns independently of what clients can submit.

</details>

### 6. What happens if a client sends an ID in a create request?

<details>
<summary>Show answer</summary>

Pydantic v2 ignores unknown fields by default. An ignored ID is discarded, so `model_dump()` cannot recover it.

Our `ProductCreate` uses `ConfigDict(extra="forbid")`. Sending an ID raises a Pydantic `ValidationError` with the error type `extra_forbidden`. This makes a client mistake visible. When FastAPI validates the request body with this model, its default request validation handler returns HTTP 422.

</details>

## 🧪 Negative testing with pytest

### 7. Why avoid `pytest.raises(Exception)` when testing a negative price?

<details>
<summary>Show answer</summary>

A typo such as `payload["prcie_minor"]` could raise a `KeyError` before Pydantic runs. A broad exception check would accept that error. Use `pytest.raises(ValidationError)` and check the field and rule so that an empty name cannot accidentally satisfy the price test.

</details>

### 8. Why inspect the exception outside the `with` block?

<details>
<summary>Show answer</summary>

When the constructor raises, Python skips the remaining statements in the block. Pytest captures the expected exception as the block exits. That is when we can inspect `exc_info.value`.

```python
with pytest.raises(ValidationError) as exc_info:
    ProductCreate(name="Laptop", sku="LAP-001", price_minor=-100)

errors = exc_info.value.errors()
assert len(errors) == 1
assert errors[0]["loc"] == ("price_minor",)
assert errors[0]["type"] == "greater_than"
```

If the constructor accepts the negative price, pytest fails the test because the expected exception never occurred.

</details>

### 9. Why check the error code instead of comparing the entire error dictionary?

<details>
<summary>Show answer</summary>

The field and error code identify the rule that failed. Pydantic can change its message wording or the version in its documentation URL while still enforcing the same rule. Comparing every key would make that harmless change fail our test.

**Follow-up:** A negative price alone cannot distinguish `gt=0` from `gt=1`. Test the boundary with two prices. Zero paise must fail and one paisa must pass.

</details>

## 🧪 Parameterized testing

### 10. What problem does parameterized testing solve?

<details>
<summary>Show answer</summary>

I use parameterization when several examples follow the same steps. I write the test logic once and supply rows of inputs and expected results. Pytest collects each row as a separate case.

For example, each row below checks that `ProductCreate` rejects a price and reports the expected error on `price_minor`.

| Input | Expected error code |
|---|---|
| `-100` | `greater_than` |
| `0` | `greater_than` |
| `100.50` | `int_type` |
| `"100"` | `int_type` |
| `True` | `int_type` |
| `None` | `int_type` |

</details>

### 11. Why prefer `@pytest.mark.parametrize` over a loop inside a test?

<details>
<summary>Show answer</summary>

Both approaches reuse code. With a plain loop, pytest sees one test. An unhandled assertion failure ends that test and skips the remaining iterations.

With parameterization, pytest reports each row individually and runs the remaining cases by default. I can also rerun just the failing case by its pytest node ID. Options such as `-x` can stop the run after the first failure.

</details>

### 12. When should I write separate test functions?

<details>
<summary>Show answer</summary>

I split tests when the setup, action or checks differ enough that one function becomes hard to follow.

- **Group together** the six invalid prices. Every row expects a validation error and checks its field and code.
- **Keep separate** the successful creation case. It inspects the returned product.
- **Keep separate** a missing-price case if it needs different setup. Omitting the key tests a missing field. Passing `None` supplies the key with an invalid value.

A useful question is whether one precise test name describes every row.

</details>

### 13. Why avoid excessive conditional logic inside parameterized tests?

<details>
<summary>Show answer</summary>

Branches make it harder to see which checks run for each row. A missing branch can silently skip an assertion. Deriving the expected outcome from the input can also repeat a mistake in the application.

In the price test, supply the expected code in each row and use the same assertions every time.

```python
assert len(errors) == 1
assert errors[0]["loc"] == ("price_minor",)
assert errors[0]["type"] == expected_error_type
```

Only the `greater_than` cases include the threshold in `ctx`. To verify the boundary directly, pair the zero-price rejection with a successful creation at one paisa. This catches a change from `gt=0` to `gt=1`.

</details>

## 🎯 Boundary values and test coverage

### 14. What is Boundary Value Analysis, and why is it important?

<details>
<summary>Show answer</summary>

The requirement defines the boundary. Boundary Value Analysis helps us choose inputs at and around that boundary to catch mistakes such as using `>=` instead of `>`.

For integer prices greater than zero, try `-1`, `0` and `1`. The most important pair is zero (the largest invalid integer) and one paisa (the smallest valid integer).

</details>

### 15. Why did all seven original tests pass when we changed `gt=0` to `gt=1`?

<details>
<summary>Show answer</summary>

For strict integer prices, the two rules disagree on exactly one input.

| Input | `gt=0` | `gt=1` |
|---|---|---|
| `-100` and `0` | Reject | Reject |
| `1` | Accept | Reject |
| `45000` | Accept | Accept |
| String, float, boolean or null | Reject on type | Reject on type |

The original tests skipped one paisa. For negative and zero prices they checked the error code `greater_than`, which is the same under both rules. The new minimum-price test catches the change by checking that a product priced at one paisa can be created.

</details>

### 16. What do descriptive pytest IDs help us do?

<details>
<summary>Show answer</summary>

They identify the scenario in local and CI reports and make individual cases easy to rerun. For example, `string-price` tells us that the input was the string `"100"`. The automatically generated label `100-int_type` can leave that unclear.

From the Stage 1 directory, run just that case with:

```bash
uv run python -m pytest tests/unit/test_product_schemas.py -k "string-price" -v
```

</details>

### 17. Do more tests guarantee better coverage?

<details>
<summary>Show answer</summary>

No. A hundred valid prices above one paisa could all miss the same bug. One well-chosen example at the minimum valid price exposes it. Ask which incorrect behaviour each test would catch.

Line coverage measures which lines ran. A test can execute a line without checking the result that matters to the requirement.

</details>

## 🧪 Test isolation and pytest fixtures

### 18. What can go wrong if a test modifies a global dictionary?

<details>
<summary>Show answer</summary>

Tests that share the same dictionary can affect each other. If one sets `payload["sku"] = None`, a later price test may receive two validation errors instead of one. The price test could pass alone and fail in the suite. This is called test order dependence.

Assigning `payload = VALID_PRODUCT` creates another reference to the same dictionary. It does not copy it.

</details>

### 19. Would a helper function solve the problem?

<details>
<summary>Show answer</summary>

Yes, provided it creates fresh data on each call. For this flat payload, a dictionary literal inside the helper gives each caller an independent dictionary.

```python
def make_product_payload():
    return {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}
```

A test can call the helper twice if it needs two independent products. A helper that returns the same global dictionary would still share mutations.

</details>

### 20. When is a pytest fixture useful if a helper already works?

<details>
<summary>Show answer</summary>

A helper is enough for simple data creation. A fixture lets pytest manage when setup runs, supply its result to tests and other fixtures, and run cleanup after a test when needed.

```python
@pytest.fixture
def valid_product_payload():
    return {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}


def test_product_create_accepts_minimum_valid_price(valid_product_payload):
    valid_product_payload["price_minor"] = 1
    product = ProductCreate(**valid_product_payload)
    assert product.price_minor == 1
```

Pytest matches the argument name to the fixture. With the default function scope, each test case, including each parameterized row, gets a fresh dictionary because this fixture builds one each time it runs. Within one test, pytest caches the fixture result, so repeated requests share that object.

Keep mutable payloads function-scoped. For resources such as a database connection, a fixture can use `yield` to provide the resource and run cleanup afterwards.

</details>

## 🧪 Fixture scope and cleanup

### 21. Why does our function-scoped fixture prevent data leakage?

<details>
<summary>Show answer</summary>

Pytest runs the fixture once per test case that requests it, including each parameterized row. Our fixture builds a new dictionary each time. When the `null-name` case changes `name` to `None`, the next case still starts with `"Laptop"`.

In our experiment, all 16 cases passed in both normal and reverse order. Sharing one dictionary across the module caused four failures in the original order.

</details>

### 22. Does function scope guarantee isolation if the fixture returns a global dictionary?

<details>
<summary>Show answer</summary>

No. Scope controls how often pytest runs the fixture. The fixture code determines which object it returns.

```python
@pytest.fixture
def valid_product_payload():
    return GLOBAL_PAYLOAD
```

Every call returns the same object. A change made by one test can affect a later test, so results can depend on execution order. Constructing the dictionary inside the fixture keeps our payloads independent.

</details>

### 23. When should I choose module or session scope?

<details>
<summary>Show answer</summary>

I choose a wider scope when setup is expensive and tests can safely share the result. I use the narrowest scope that gives the reuse I need.

| Scope | Example | Why it fits |
|---|---|---|
| Function | Product payload | Each case changes its own dictionary. |
| Module | A large read-only catalogue loaded by one test file | Tests in that file can reuse the parsed data. |
| Session | A temporary PostgreSQL server for the test suite | Starting the server is expensive. Keep each test's data isolated separately. |

Sharing a database server still requires isolation for rows written by tests. For example, roll back each test's transaction if all writes use that transaction.

</details>

### 24. How do `return` and `yield` differ inside a fixture?

<details>
<summary>Show answer</summary>

`return` supplies the value and ends the fixture function. It suits our product dictionary because it needs no cleanup.

`yield` supplies the value and pauses the fixture. Pytest resumes it when the fixture scope ends. With the default function scope, cleanup runs after the test, even if an assertion fails.

```python
import sqlite3

import pytest


@pytest.fixture
def db_connection():
    connection = sqlite3.connect(":memory:")
    try:
        yield connection
    finally:
        connection.close()
```

This example uses Python's built-in SQLite for a small demonstration. If the fixture were module-scoped, the connection would stay open until the module finished.

</details>

## 🛠️ Ruff, pre-commit and GitHub Actions

### 25. What is the difference between a formatter and a linter?

<details>
<summary>Show answer</summary>

A formatter makes code layout consistent. For example, `ruff format` changes `"name"    :    "Laptop"` to `"name": "Laptop"` inside a dictionary.

A linter checks code against rules. For example, `ruff check` can flag an unused import or an undefined variable. Our hook runs `ruff check --fix` to apply available safe fixes, then formats the result. We still need pytest to verify behaviour such as rejecting zero-price products.

</details>

### 26. Why does pre-commit stop a commit after fixing the code?

<details>
<summary>Show answer</summary>

Git commits the snapshot staged with `git add`. A hook that edits a file changes the working copy. Pre-commit stops so I can review those edits and decide what belongs in the commit.

- `git diff` shows changes since staging, including hook edits.
- Stage the changes you want, then use `git diff --staged` to see what Git would commit.
- Retry the commit if the staged diff contains changes you intend to keep.

If formatting was the only experiment and Ruff restored the original file, staging it again leaves no change to commit.

</details>

### 27. Why run GitHub Actions when we have local hooks?

<details>
<summary>Show answer</summary>

Local hooks give fast feedback. Someone else might push from a clone where the hook was never installed. GitHub Actions independently checks the submitted code using the same Ruff version.

Our [Stage 1 workflow](../../.github/workflows/stage-1-ruff.yml) runs lint and formatting checks on relevant pushes and pull requests. It reports problems without editing files. Running pytest and requiring a passing check before merge are separate decisions.

</details>

### 28. How do `uv tool install pre-commit` and `pre-commit install` differ?

<details>
<summary>Show answer</summary>

| Command | What it does | When to run it |
|---|---|---|
| `uv tool install pre-commit` | Installs the command-line tool for my user environment | Once per environment |
| `pre-commit install` | Registers the Git hook in the current clone | Once per clone |
| `pre-commit run --all-files` | Runs the hooks now on all matching tracked files | Whenever I want a full check |

The [hook configuration](../../.pre-commit-config.yaml) limits our checks to Stage 1 Python files. After installation, a normal commit checks matching staged files automatically.

</details>

## 📦 Request fields and response serialization

### 29. How does a missing field differ from a null field?

<details>
<summary>Show answer</summary>

A missing field has no key in the request. A null field has a key with the explicit JSON value `null`, which becomes `None` in Python. Required and nullable are separate decisions.

| Change to a valid product payload | Pydantic result |
|---|---|
| `del payload["name"]` | `missing` |
| `payload["name"] = None` | `string_type` |
| `payload["name"] = ""` | `string_too_short` |

For a partial update, an API might treat an omitted field as “leave unchanged” and an explicit null as “clear this value” if the field allows it.

</details>

### 30. Why reject a client-supplied database ID during product creation?

<details>
<summary>Show answer</summary>

Our database assigns the internal ID. Rejecting a supplied ID makes ownership of that field clear and catches client mistakes early. Accepting arbitrary IDs could also cause collisions if they reach persistence. A client can still supply a business identifier such as the SKU.

`ProductCreate` rejects an extra `id` with `extra_forbidden`. `ProductResponse` requires an ID so clients can refer to the saved product.

</details>

### 31. How do `dict.pop()` and `del` differ?

<details>
<summary>Show answer</summary>

Both remove a key in place. Use `del payload["sku"]` to remove it. Use `sku = payload.pop("sku")` to also keep the removed value. Both raise `KeyError` for an absent key unless you supply a default to `pop`, such as `payload.pop("sku", None)`.

In a missing-field test, omitting the default helps catch a typo in the field name or an incomplete fixture.

</details>

### 32. Why test a response schema when our application generates the data?

<details>
<summary>Show answer</summary>

Clients depend on the fields and types they receive. A refactor could omit the generated ID, change a field name or expose an internal field. Schema tests check the model's behaviour. A separate endpoint test checks the actual HTTP status and JSON body returned by FastAPI.

</details>

### 33. When should we compare the full output of `model_dump()`?

<details>
<summary>Show answer and a test using the product fixture</summary>

Call `model_dump()` on a Pydantic instance to get a Python dictionary. Use `model_dump_json()` for a JSON string.

```python
def test_product_response_accepts_valid_input(valid_product_payload):
    product = ProductResponse(id=101, **valid_product_payload)
    actual = product.model_dump()

    assert actual == {"id": 101, **valid_product_payload}
    assert type(actual["id"]) is int
    assert type(actual["price_minor"]) is int
```

This fixture already contains normalized values. The expected dictionary combines those values with the generated ID. An exact comparison catches missing, changed and unexpected fields. Keep the type checks because Python treats `45000` and `45000.0` as equal.

Compare the entire dictionary when the exact set of fields matters. If clients allow additional fields, checking only the required fields may be appropriate. For Pydantic errors, check the relevant location and error code. Wording and documentation URLs can change independently of the validation rule.

</details>

## 🗃️ Repository design and persistence

### 34. Why keep database queries out of our FastAPI endpoints?

<details>
<summary>Show answer</summary>

The router handles the HTTP contract, the service coordinates a use case, and the repository handles queries and writes. This lets us change how a product is fetched without rewriting the endpoint. A background import can reuse the same creation service without having to simulate an HTTP request.

A change that affects the public contract can still require changes across layers. For example, introducing a new required field may affect both validation and storage.

</details>

### 35. Who decides what happens when a SKU already exists?

<details>
<summary>Show answer and a concurrency example</summary>

The service applies the rule that creating a second product with the same SKU is a conflict. PostgreSQL enforces uniqueness with a `UNIQUE` constraint on the required SKU column.

Two requests can both look up `LAP-001` before either inserts it. Both see an available SKU. If the first insert commits, the constraint prevents the second from creating a duplicate. A preliminary lookup is optional and cannot guarantee uniqueness.

The persistence code identifies the specific SKU constraint violation. The transaction owner rolls back the failed transaction. The service reports a duplicate-SKU error, and the HTTP layer maps it to `409 Conflict`. Other integrity errors may have different causes.

</details>

### 36. Should the repository raise HTTP 404 when it finds no product?

<details>
<summary>Show answer</summary>

A successful query can return no rows. A repository lookup can return `None` and let the service interpret the result.

- During retrieval, a missing product can lead to `ProductNotFound`, which the HTTP layer maps to `404`.
- During creation, a missing SKU can mean the service can proceed with the insert.

A database outage is a separate failure. Returning `None` for an outage would incorrectly suggest that the product does not exist.

</details>

### 37. How do a Pydantic schema and a SQLAlchemy ORM model differ?

<details>
<summary>Show answer</summary>

Pydantic validates and serializes data. In our API, `ProductCreate` describes accepted input and `ProductResponse` describes output. SQLAlchemy maps Python objects to database rows and uses a session to track and persist changes.

One product table can support both schemas. The database generates the ID, so the create request omits it and the response includes it. A mapped class describes the table in Python. A migration applies schema changes to the database.

</details>

## 🗄️ Designing the PostgreSQL products table

These are proposed Stage 1 choices. The examples assume one currency and case-insensitive SKU matching.

### 38. Should the primary key be an integer or a UUID?

<details>
<summary>Show answer</summary>

For a single PostgreSQL database, I would use `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`. It matches the existing `ProductResponse.id: int`. A UUID is useful when independent systems need to generate IDs before inserting rows. Random UUIDs are harder to guess, but protected operations still require authorization.

</details>

### 39. Should product names and SKUs use TEXT or VARCHAR?

<details>
<summary>Show answer</summary>

Both store values such as `LAP-001`. Choose `VARCHAR(n)` when a maximum length is part of the contract. Our schemas currently have no maximum, so I would start with `TEXT NOT NULL` and mirror the nonblank rule in a database check. For example, `CHECK (btrim(name) <> '')` rejects empty and ordinary space-only names. PostgreSQL's default `btrim` does not cover all whitespace stripped by Python.

</details>

### 40. How should we choose a type for price_minor?

<details>
<summary>Show answer</summary>

Choose by unit, precision and maximum price per product. In paise, ₹450.00 becomes `45000`. A PostgreSQL `INTEGER` holds up to 2,147,483,647 paise, or ₹2,14,74,836.47. I would choose `BIGINT` for headroom. Align the API maximum with the supported range or a lower business limit.

Use `NUMERIC(p, s)` when storing exact decimal amounts directly. Floating-point types can round decimal fractions.

</details>

### 41. Why add a database CHECK if Pydantic validates positive prices?

<details>
<summary>Show answer</summary>

Pydantic gives callers early feedback. PostgreSQL protects every write, including SQL scripts and imports that skip the API. Use `price_minor BIGINT NOT NULL CHECK (price_minor > 0)`. The check alone permits SQL null because the comparison evaluates to unknown. Test that zero fails and one paisa succeeds.

</details>

### 42. Who should maintain created_at and updated_at?

<details>
<summary>Show answer</summary>

For consistent behaviour across writers, use PostgreSQL `TIMESTAMPTZ` columns with `NOT NULL DEFAULT statement_timestamp()` for both. The default supplies a value on insert when the column is omitted. On update, leave `created_at` unchanged and use a row-level `BEFORE UPDATE` trigger to set `NEW.updated_at` to `statement_timestamp()`.

A default alone does not refresh a timestamp on update. An application-managed update is simpler if all writers reliably use the same code path. PostgreSQL's `now()` tracks transaction start, while `statement_timestamp()` tracks statement start.

</details>

### 43. Does a unique SKU need another index?

<details>
<summary>Show answer</summary>

PostgreSQL creates a unique B-tree index for `sku TEXT NOT NULL UNIQUE`. The same index supports `WHERE sku = 'LAP-001'`. Frequent equality lookups are no reason to duplicate it. Another index costs storage and write work.

For our proposed uppercase storage convention, normalize the lookup value before querying. A plain unique constraint alone would still allow mixed-case variants under ordinary case-sensitive equality.

</details>

Further reading: [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html), [numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html), [character types](https://www.postgresql.org/docs/current/datatype-character.html), [timestamp functions](https://www.postgresql.org/docs/current/functions-datetime.html) and [OWASP object access checks](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html).

### 44. How should we handle case-insensitive SKUs?

<details>
<summary>Show the Stage 1 decision and proposed implementation</summary>

**Decision:** `LAP-001`, `lap-001` and `Lap-001` identify the same product. A lookup using any variant should find it. Creating a second product with that SKU should return HTTP 409.

**Proposed implementation:** Trim surrounding whitespace and uppercase only the SKU. For example, `"  Lap-001  "` becomes `"LAP-001"`. Preserve the capitalization of product names. Reuse the same normalization rule for creates, imports and lookups.

In PostgreSQL, pair `NOT NULL UNIQUE` with a check such as `CHECK (sku <> '' AND sku = upper(btrim(sku)))` for ordinary spaces and the example codes. Direct writes must use the normalized form. If international SKUs are required, verify that Python and PostgreSQL case and whitespace rules agree for the supported characters.

Test normalization in the schema, duplicate rejection in the database and case-insensitive retrieval through the API.

</details>

## 🧩 Pydantic field validators and SKU normalization

### 45. Why avoid setting str_to_upper=True on the whole model?

<details>
<summary>Show answer</summary>

The model-wide setting would uppercase both the product name and SKU. Our [ProductCreate schema](app/schemas/products.py) uses a validator on `sku` alone. That lets us store `LAP-001` while preserving the capitalization of `MacBook Pro`.

</details>

### 46. Why is application-level SKU normalization insufficient for database integrity?

<details>
<summary>Show answer</summary>

SQL scripts and imports can bypass the API. Even two requests that both normalize to `LAP-001` can race to insert it. The proposed PostgreSQL design uses a check for the normalized form and a unique constraint to prevent duplicate rows. PostgreSQL only enforces the rules we configure.

</details>

### 47. How do normalization and validation differ?

<details>
<summary>Show answer</summary>

Normalization converts equivalent inputs into a consistent representation. Validation checks whether the value satisfies the rules. They can happen in the same pipeline.

- `"  Lap-001  "` becomes `"Lap-001"` after trimming. It passes the length check and becomes `"LAP-001"`.
- `"   "` becomes an empty string. It fails `min_length=1` before the uppercase validator runs.

</details>

### 48. Why use @classmethod on normalize_sku?

<details>
<summary>Show answer</summary>

Python binds the method to the model class and passes that class as `cls`. Field validation runs during construction, so the method can work with the field value without relying on a completed instance. Our method only needs `value`. Pydantic v2 can infer a class method from a `cls` signature, but the explicit decorator makes the binding clear.

</details>

### 49. How do before and after field validators differ?

<details>
<summary>Show answer</summary>

A `before` validator receives raw input. Its return value goes through normal field validation. It may receive `None` or a number, so calling string methods immediately can fail.

An `after` validator runs only after that field passes its built-in checks. This is the default, so our code can safely call `upper()` on a validated string.

```python
@field_validator("sku")
@classmethod
def normalize_sku(cls, value: str) -> str:
    return value.upper()
```

Use `before` when raw input needs preprocessing before parsing. Use `after` when the operation depends on the validated type. Always return the resulting value.

</details>

## 🗄️ SQLAlchemy declarative mapping

### 50. Why use a common Base for related ORM models?

<details>
<summary>Show answer</summary>

Our models share one metadata collection and one ORM registry. This makes it easier to resolve foreign keys between tables, refer to related classes by name and give Alembic a single collection of table definitions to compare with the database.

Independent bases normally have separate collections. They can make sense for unrelated databases. Import the model modules before inspecting the metadata so their class definitions have run.

</details>

### 51. How does metadata differ from a record?

<details>
<summary>Show answer</summary>

Metadata describes the table structure. A record contains the values for one row.

| Schema metadata | Example row value |
|---|---|
| products.id is a BIGINT primary key | 101 |
| products.sku is unique text | LAP-001 |
| products.price_minor is a positive BIGINT | 45000 |

A table can have a complete definition and zero rows. An empty `Base.metadata.tables` means this metadata collection has no registered table definitions. It tells us nothing about the rows in PostgreSQL.

</details>

### 52. Does defining a declarative ORM model create a PostgreSQL table?

<details>
<summary>Show answer</summary>

When Python executes the declarative class definition, SQLAlchemy builds the table description and maps the class in memory. Importing the model module is enough to run that definition. No separate manual mapping step is needed for this style.

A physical table requires SQL to run against a database. In this project we plan to review and apply an Alembic migration. Generating a migration file alone does not apply it.

After importing the mapped Product class, inspect the two sides of the mapping.

```python
print(list(Base.metadata.tables))  # Table names
print([m.class_.__name__ for m in Base.registry.mappers])  # Class names
print(Product.__table__ is Base.metadata.tables["products"])  # True
```

</details>

### 53. Why keep models and schemas separate?

<details>
<summary>Show answer</summary>

One stored product can have multiple API representations. The ORM model maps a Python object to the products table. Pydantic schemas describe the data clients can send or receive.

| Field | ProductCreate | Product ORM model (planned) | ProductResponse |
|---|---|---|---|
| id | Forbidden | Database-generated key | Required |
| sku | Trim and uppercase | Unique stored value | Required |
| created_at | Forbidden | Database timestamp | Omitted |

This separation lets us add an internal column without automatically exposing it to clients. The directory names are a project convention.

</details>

## 🔍 Inspecting the first Product mapping

### 54. Why did importing Product change Base.metadata.tables?

<details>
<summary>Show answer</summary>

On the first import, Python executes the module, including the `Product(Base)` class definition. SQLAlchemy reads `__tablename__` and the column declarations, registers the table in the shared metadata and creates the mapper for `Product`. The column name `id` has no special role in triggering this process.

Before import, both collections were empty. Afterwards, the table key was `products` and the mapped class was `Product`. No PostgreSQL connection was needed.

</details>

### 55. Why specify both Mapped[int] and BigInteger?

<details>
<summary>Show answer</summary>

`Mapped[int]` describes an ORM attribute with a Python integer value on an instance. SQLAlchemy normally infers SQL `INTEGER` for that annotation. Passing `BigInteger` to `mapped_column()` explicitly selects PostgreSQL's wider `BIGINT` type. Both SQL types use Python integers.

</details>

### 56. Why is the primary key non-nullable?

<details>
<summary>Show answer</summary>

A primary key uniquely identifies each row. PostgreSQL requires every primary-key column to be non-null. In this mapping, `primary_key=True` implies `nullable=False`. The identity setting handles generation of the value, which is a separate responsibility.

</details>

### 57. What does Product.__table__ represent?

<details>
<summary>Show answer and inspect the object</summary>

`Product.__table__` is the SQLAlchemy `Table` object describing the mapped table in memory. Printing it displays its name. Use `.name` for the name string and `.c` for the column collection.

```python
print(Product.__tablename__)          # products
print(type(Product.__table__).__name__)  # Table
print(Product.__table__.name)         # products
print(Product.__table__.c.id.type)    # BIGINT
print(Product.__table__ is Base.metadata.tables["products"])  # True
```

The last expression uses Python's `is` operator. Both references point to the very same object.

</details>

## 🗃️ Nullability, uniqueness and indexes

### 58. How do nullable=False and unique=True differ?

<details>
<summary>Show answer</summary>

`nullable=False` requires a non-null value in every row. It allows duplicates unless another rule prevents them. `unique=True` prevents repeated non-null values in a single column. Our product names may repeat, while each SKU must be present and unique.

</details>

### 59. Why does Mapped[str] imply a non-nullable column?

<details>
<summary>Show answer</summary>

SQLAlchemy reads the annotation during declarative mapping. For an ordinary column with no explicit nullability setting, `Mapped[str]` excludes Python `None`, so SQLAlchemy generates `NOT NULL`. The annotation `Mapped[str | None]` allows it. An explicit `nullable=` setting overrides this inference. The database enforces the constraint when writing rows.

</details>

### 60. Can a nullable column also be unique?

<details>
<summary>Show answer</summary>

Yes. For example, an optional external reference can be unique when supplied. By default, PostgreSQL lets several rows have NULL in that column. A second occurrence of the same non-null reference fails. PostgreSQL also supports `UNIQUE NULLS NOT DISTINCT` to permit at most one NULL in a single-column unique constraint. A primary key always requires a value.

</details>

### 61. Why can Product.__table__.indexes be empty with a unique SKU?

<details>
<summary>Show answer and inspect the mapping</summary>

With `mapped_column(Text, unique=True)` and no index flag, SQLAlchemy adds a `UniqueConstraint` to the table. The in-memory collection of `Index` objects can still be empty. PostgreSQL creates a supporting unique B-tree index when the constraint is applied.

```python
from app.models.product import Product

table = Product.__table__
print(table.columns.keys())
for constraint in table.constraints:
    print(type(constraint).__name__, constraint.columns.keys())
```

Look for `UniqueConstraint ['sku']`. An ID-only mapping also shows an empty index set, so that set alone cannot confirm SKU uniqueness.

</details>

### 62. Does NOT NULL reject empty or whitespace-only text?

<details>
<summary>Show answer</summary>

No. Both `''` and `'   '` are strings. For ordinary spaces, `CHECK (btrim(name) <> '')` rejects both. Keep `NOT NULL` because a check that evaluates to SQL unknown permits the row. PostgreSQL's default `btrim` removes spaces, so consider tabs and other whitespace separately when aligning the database rule with Pydantic.

</details>

References: [SQLAlchemy annotated mapping](https://docs.sqlalchemy.org/en/20/orm/declarative_tables.html), [SQLAlchemy column metadata](https://docs.sqlalchemy.org/en/20/core/metadata.html), [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html).

## 🛡️ Product table constraints

### 63. What does __table_args__ do in SQLAlchemy?

<details>
<summary>Show answer</summary>

It passes table-level arguments to SQLAlchemy when it constructs the table. Our [Product model](app/models/product.py) supplies three named `CheckConstraint` objects in a tuple. Other uses include composite unique constraints, indexes and table options.

</details>

### 64. Why give constraints meaningful names?

<details>
<summary>Show answer</summary>

A name like `ck_products_price_minor_positive` identifies the exact rule that failed. The application can use the reported constraint name to classify the error without parsing message text. A migration can also refer to that name when replacing the constraint.

</details>

### 65. How do column-level and table-level constraints differ?

<details>
<summary>Show answer</summary>

A column-level check is declared next to its column. A table-level check is declared separately and can reference one or several columns in the same row.

Our `CHECK (price_minor > 0)` is a table-level check on one column. A hypothetical `CHECK (discounted_price <= price_minor)` compares two columns. Both evaluate the row being written.

</details>

### 66. Why keep NOT NULL alongside CHECK (price_minor > 0)?

<details>
<summary>Show answer</summary>

A SQL check rejects a row when the expression is false. With a null price, `NULL > 0` evaluates to unknown, which passes the check. The separate `NOT NULL` constraint rejects the null price. Zero and negative values fail the positive-price check.

</details>

### 67. Does CHECK (sku = upper(sku)) convert lowercase input to uppercase?

<details>
<summary>Show answer</summary>

No. PostgreSQL computes the uppercase value for comparison. The check never assigns it back to the column.

| Input | Direct insert under our SKU check | Through ProductCreate |
|---|---|---|
| `LAP-001` | Passes | Keeps `LAP-001` |
| `lap-001` | Fails | Produces `LAP-001` |
| `" LAP-001 "` | Fails | Produces `LAP-001` |

These examples consider the format check alone. Uniqueness is enforced separately. The full SKU rule also excludes empty strings and uses `btrim` for surrounding spaces. Its default trimming does not cover all whitespace characters.

</details>
