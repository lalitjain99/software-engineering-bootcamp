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
