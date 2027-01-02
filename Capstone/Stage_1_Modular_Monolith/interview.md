# Stage 1 · Interview checkpoints

Pick a question and try to answer it aloud. Open the example, predict the result, then read the explanation. For a quick revision round, use the first sentence of each answer and explain one example in your own words.

| Questions | Topic |
|---|---|
| 1–3 | [Unit testing with pytest](#topic-1) |
| 4–6 | [Product schemas and validation](#topic-4) |
| 7–9 | [Negative testing with pytest](#topic-7) |
| 10–13 | [Parameterized testing](#topic-10) |
| 14–17 | [Boundary values and test coverage](#topic-14) |
| 18–20 | [Test isolation and pytest fixtures](#topic-18) |
| 21–24 | [Fixture scope and cleanup](#topic-21) |
| 25–28 | [Ruff, pre-commit and GitHub Actions](#topic-25) |
| 29–33 | [Request fields and response serialization](#topic-29) |
| 34–37 | [Repository design and persistence](#topic-34) |
| 38–44 | [Designing the PostgreSQL products table](#topic-38) |
| 45–49 | [Pydantic field validators and SKU normalization](#topic-45) |
| 50–53 | [SQLAlchemy declarative mapping](#topic-50) |
| 54–57 | [Inspecting the first Product mapping](#topic-54) |
| 58–62 | [Nullability, uniqueness and indexes](#topic-58) |
| 63–67 | [Product table constraints](#topic-63) |
| 68–72 | [Product timestamps](#topic-68) |
| 73–77 | [Why database migrations matter](#topic-73) |
| 78–84 | [PostgreSQL roles, ownership and connections](#topic-78) |
| 85–87 | [Python connections, credentials and pooling](#topic-85) |
| 88–91 | [Psycopg cursors and transaction states](#topic-88) |
| 92–97 | [Commit, rollback and connection lifetime](#topic-92) |
| 98–100 | [Testing the health endpoint and understanding pytest collection](#topic-98) |
| 101–103 | [Testing the products endpoint without PostgreSQL](#topic-101) |
| 104–112 | [Product fixtures and monkeypatching](#topic-104) |
| 113–119 | [Checking complete and empty responses](#topic-113) |
| 120–127 | [Primary keys and the SQLAlchemy identity map](#topic-120) |
| 128–137 | [Service design and missing products](#topic-128) |
| 138–145 | [Reading and handling Python exceptions](#topic-138) |
| 146–149 | [Product paths, validation and missing IDs](#topic-146) |
| 150–154 | [Centralized exception handling in FastAPI](#topic-150) |
| 155–159 | [Testing a missing product by ID](#topic-155) |
| 160–164 | [Sharing a product lookup fixture](#topic-160) |
| 165–169 | [Testing invalid product IDs](#topic-165) |

### Try the examples

We use a laptop with SKU (stock keeping unit) `LAP-001`. That code identifies the product. We store prices in paise, so `45000` means ₹450.00.

From the repository root, run these commands.

```sh
cd Capstone/Stage_1_Modular_Monolith
uv run python
```

Use this setup for the schema examples. Reset the dictionary before each experiment. Writing `ProductCreate(**payload)` passes each key and value as a named argument, just like writing `ProductCreate(name="Laptop", sku="LAP-001", price_minor=45000)`.

```python
import pytest
from pydantic import ValidationError
from app.schemas.products import ProductCreate, ProductResponse

payload = {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}
```

For the full examples, see the [product schemas](app/schemas/products.py), [unit tests](tests/unit/test_product_schemas.py), [shared Base](app/db/base.py) and [Product model](app/models/product.py). Some snippets show just part of a test or class. To run the project tests, exit Python and run `uv run python -m pytest tests/unit/test_product_schemas.py` from the same directory.

The SQL examples describe PostgreSQL behaviour. Try writes only in a practice database with the matching table. You can inspect the model in Python without a database connection.

<a name="topic-1"></a>

## 🧪 Unit testing with pytest

### 1. If a test already passes, why add another assertion?

<details>
<summary>Would a price of 45000.0 pass?</summary>

**An assertion is a claim the test checks.** Add one when you have another requirement that could break independently.

Our price is 45,000 paise. A developer accidentally changes the output from an integer to a float. Which line catches the mistake?

```python
price = 45000.0
print(price == 45000)  # True
print(type(price) is int)  # False
```

The first line checks the amount. Python considers those numbers equal. The second checks how the amount is represented. That is why our test keeps both assertions.

**Try explaining it aloud.** A passing test tells me which checks held for the input I tried. To prove the API also rejects the string `"45000"`, I need a test that actually supplies a string.

</details>

### 2. How do `type(value) is int` and `isinstance(value, int)` differ?

<details>
<summary>Why does True count as an integer in Python?</summary>

**`type(value) is int` asks for exactly the built-in integer type.** `isinstance(value, int)` also accepts types derived from `int`.

| Value | `type(value) is int` | `isinstance(value, int)` |
|---|---|---|
| `45000` | True | True |
| `45000.0` | False | False |
| `True` | False | True |

The last row surprises many people. Python defines `bool` as a subclass of `int`, so `isinstance(True, int)` returns `True`. That doesn't make `True` a sensible price.

Use the exact check when the output must be a plain integer. To test what the API accepts, also send `True` as input and verify that Pydantic rejects it.

</details>

### 3. How can pytest run a test without `import pytest`?

<details>
<summary>Who finds the test, and who checks the result?</summary>

**Pytest finds and runs the function. Python supplies the `assert` statement.** A test only needs to import pytest when it uses a name from that package.

Imagine a small file called `test_price.py` containing just this function.

```python
def test_one_rupee_in_paise():
    assert 100 * 1 == 100
```

Run `uv run python -m pytest test_price.py`. Pytest finds the function because its name starts with `test_`. Python already understands `assert`.

Our real test file also calls `pytest.raises` and `pytest.mark.parametrize`. Keep `import pytest` there. Removing it would leave Python unable to resolve those names.

</details>

<a name="topic-4"></a>

## 📦 Product schemas and validation

### 4. Why inherit from Pydantic’s `BaseModel` when Python already has type annotations?

<details>
<summary>What happens when a string reaches an integer field?</summary>

**An annotation describes what we expect. Pydantic uses that description to check incoming data.**

```python
price_minor: int = "45000"
print(type(price_minor).__name__)  # str
```

Python allows that assignment at runtime. A type checker can flag it before execution. Now try the same value through our schema.

```python
try:
    ProductCreate(name="Laptop", sku="LAP-001", price_minor="45000")
except ValidationError as exc:
    print(exc.errors()[0]["type"])  # int_type
```

In `Field(gt=0, strict=True)`, `strict=True` makes the field reject the string. An integer such as `0` gets past the type check and then fails `gt=0`, which means “greater than zero”.

</details>

### 5. Why keep separate request and response schemas?

<details>
<summary>Who supplies the product ID?</summary>

**The client describes the product. The server gives the saved product an ID.** The two messages therefore have different required fields.

| Field | Create request | Successful response |
|---|---|---|
| `name` | `"Laptop"` | `"Laptop"` |
| `sku` | `"lap-001"` | `"LAP-001"` |
| `price_minor` | `45000` | `45000` |
| `id` | Omitted | `101` |

With one model and a required ID, a client could never submit this request. Making the ID optional would allow a successful response to omit it. Two schemas let us express both rules directly.

</details>

### 6. What happens if a client sends an ID in a create request?

<details>
<summary>What if someone copies a response into a new request?</summary>

**Our create schema rejects the extra ID.** Pydantic normally ignores unknown fields, so we explicitly set `extra="forbid"`.

```python
try:
    ProductCreate(id=101, **payload)
except ValidationError as exc:
    error = exc.errors()[0]
    print(error["loc"], error["type"])  # ('id',) extra_forbidden
```

Imagine an edit form accidentally sending the old ID when a user clicks “Create another”. Ignoring the field hides the mistake. Rejecting it tells the caller exactly what to remove.

In Python you get `ValidationError`. With FastAPI's default request validation, the client would receive HTTP 422. If you use the default ignore policy instead, an ignored ID is discarded and `model_dump()` cannot recover it.

</details>

<a name="topic-7"></a>

## 🧪 Negative testing with pytest

### 7. Why avoid `pytest.raises(Exception)` when testing a negative price?

<details>
<summary>How could a spelling mistake make a broken test pass?</summary>

**Expect the specific exception your operation should raise.** Otherwise the test can pass before it even reaches the code you meant to check.

```python
# Deliberately flawed
with pytest.raises(Exception):
    ProductCreate(name="Laptop", sku="LAP-001", price_minor=payload["prcie_minor"])
```

Spot the typo in `prcie_minor`. Python looks up that key first and raises `KeyError`. Since `KeyError` is a kind of `Exception`, the test passes even though Pydantic never saw the price.

Use `pytest.raises(ValidationError)`. Then check the field and error code, because an empty name can also raise `ValidationError`.

</details>

### 8. Why inspect the exception outside the `with` block?

<details>
<summary>Which lines run after a negative price raises an error?</summary>

**Once an exception is raised, Python skips the remaining lines inside that block.** Pytest catches the expected error as it exits the block.

```python
with pytest.raises(ValidationError) as exc_info:
    ProductCreate(name="Laptop", sku="LAP-001", price_minor=-100)

errors = exc_info.value.errors()
assert len(errors) == 1
assert errors[0]["loc"] == ("price_minor",)
assert errors[0]["type"] == "greater_than"
```

Read the test in three steps.

1. The constructor rejects `-100` and raises `ValidationError`.
2. Pytest stores the exception. The `.value` in `exc_info.value` gives us that exception object.
3. The checks outside the block verify that exactly one rule failed, on the right field, for the right reason.

If the constructor accepts `-100`, pytest fails the test with `DID NOT RAISE`. If you put the assertions inside the block after the constructor, Python skips them on the expected error path.

</details>

### 9. Why check the error code instead of comparing the entire error dictionary?

<details>
<summary>Would a new documentation URL break the price rule?</summary>

**Check the parts of the error that tell you what happened.** Our first negative-price test compared every entry in the error dictionary.

| Error detail | Example | Why check it? |
|---|---|---|
| `loc` | `("price_minor",)` | Was the price rejected? |
| `type` | `"greater_than"` | Did the positive-price rule fail? |
| `msg` | `"Input should be greater than 0"` | Wording can change between releases. |
| `url` | Link containing a library version | A version change can break a full comparison. |

The comma in `("price_minor",)` makes it a one-item tuple. Pydantic uses a sequence of names so it can also point to fields inside nested objects.

**One more check.** Both `gt=0` and `gt=1` can give the same code for `-100`. To catch the wrong threshold, try `1` as well. See Q15.

</details>

<a name="topic-10"></a>

## 🧪 Parameterized testing

### 10. What problem does parameterized testing solve?

<details>
<summary>How do six rows become six test cases?</summary>

**Parameterization lets you write the steps once and change the inputs and expected results.** Each row gets its own result in pytest.

| Input | Expected error code |
|---|---|
| `-100` | `greater_than` |
| `0` | `greater_than` |
| `100.50` | `int_type` |
| `"100"` | `int_type` |
| `True` | `int_type` |
| `None` | `int_type` |

Here is a two-row version you can read from top to bottom.

```python
@pytest.mark.parametrize(
    "price, expected_code",
    [(-100, "greater_than"), ("100", "int_type")],
)
def test_bad_price(valid_product_payload, price, expected_code):
    valid_product_payload["price_minor"] = price
    with pytest.raises(ValidationError) as exc:
        ProductCreate(**valid_product_payload)

    error = exc.value.errors()[0]
    assert error["loc"] == ("price_minor",)
    assert error["type"] == expected_code
```

On the first run, pytest supplies `-100` and `"greater_than"`. On the second it supplies `"100"` and `"int_type"`. The first argument comes from a fixture, a function that prepares data for the test. See Q20.

</details>

### 11. Why prefer `@pytest.mark.parametrize` over a loop inside a test?

<details>
<summary>Suppose the second of six cases fails</summary>

**A loop lives inside one test. Pytest treats each parameterized row as a separate test.**

Imagine six prices. Only the expectation for the second price is wrong.

| What happens? | Plain loop | Parameterized test |
|---|---|---|
| First case | Passes inside the loop | Reported as passed |
| Second case | Assertion ends the function | Reported as failed |
| Remaining four | Skipped | Run by default |
| Summary | 1 failed | 1 failed, 5 passed |

This matters when several cases break at once. You can see the failures in one run and rerun one case by name. The `-x` option deliberately stops pytest after its first failure.

</details>

### 12. When should I write separate test functions?

<details>
<summary>Can the same test describe a missing price and a null price?</summary>

**Group cases that follow the same steps. Split them when you have to change what the test does or what success looks like.**

| Scenario | What we do | What we check |
|---|---|---|
| Negative or zero price | Assign a price | Same field and `greater_than` |
| Null price | Assign `None` | Same field and `int_type` |
| Missing price | Remove the key | `missing` |
| One paisa | Create a valid product | Returned price equals `1` |

The first two rows fit `test_product_create_rejects_invalid_price`. The third fits a test that removes required fields. The fourth needs the returned object, so it gets its own success test.

**Quick decision.** Can you describe every row with one precise test name?

</details>

### 13. Why avoid excessive conditional logic inside parameterized tests?

<details>
<summary>How could a test skip its own assertion?</summary>

**Too many branches can leave a case unchecked.** Suppose a test catches a validation error and then does this.

```python
if price == 0:
    assert error["type"] == "greater_than"
elif isinstance(price, str):
    assert error["type"] == "int_type"
```

For `price=None`, neither branch runs. The test can pass even if the error came from the wrong field.

Instead, supply the expected code in each row, then use the same checks for every case.

```python
assert len(errors) == 1
assert errors[0]["loc"] == ("price_minor",)
assert errors[0]["type"] == expected_error_type
```

Only some errors include extra details such as `ctx["gt"]`. For the threshold itself, test that zero fails and one paisa succeeds.

</details>

<a name="topic-14"></a>

## 🎯 Boundary values and test coverage

### 14. What is Boundary Value Analysis, and why is it important?

<details>
<summary>Which prices would expose an off-by-one error?</summary>

**Boundary Value Analysis means testing where the expected result changes.** A price must be a whole number of paise greater than zero. The change from invalid to valid happens between 0 and 1.

| Price | Expected | What it tells us |
|---|---|---|
| `-1` | Reject | Negative prices are invalid. |
| `0` | Reject | Changing `> 0` to `>= 0` would break this case. |
| `1` | Accept | Changing `> 0` to `> 1` would break this case. |

A normal price like `45000` passes all three versions of the rule. That is why a realistic example and a boundary example serve different purposes.

</details>

### 15. Why did all seven original tests pass when we changed `gt=0` to `gt=1`?

<details>
<summary>Replay the bug our eighth test caught</summary>

**The original seven cases never supplied the one integer that separates the two rules.**

| Input | `gt=0` | `gt=1` |
|---|---|---|
| `-100` and `0` | Reject | Reject |
| `1` | Accept | Reject |
| `45000` | Accept | Accept |
| String, float, boolean or null | Reject on type | Reject on type |

Even the error code was identical for `-100` and `0` under both rules. The invalid types failed before the number was compared.

When we tried the stricter rule in a temporary copy, the seven old tests passed. The new test, `test_product_create_accepts_minimum_valid_price`, failed while creating a product at one paisa.

**Interview takeaway.** I choose an input that would behave differently if someone made the most likely mistake.

</details>

### 16. What do descriptive pytest IDs help us do?

<details>
<summary>Was 100 a string or an integer?</summary>

**A useful test ID explains the case in a failure report.** The label `100-int_type` hides the quotation marks that distinguish `"100"` from `100`.

```python
pytest.param("100", "int_type", id="string-price")
```

With that row in the decorator, a failed test ends in `[string-price]`. The person reading the report knows which input to investigate without opening the test file.

Run only that case from the Stage 1 directory.

```bash
uv run python -m pytest tests/unit/test_product_schemas.py -k "string-price" -v
```

</details>

### 17. Do more tests guarantee better coverage?

<details>
<summary>What could 100 passing tests still miss?</summary>

**More examples help when they exercise a new behaviour.** Try the integers 100 through 199. All 100 pass with either `gt=0` or the incorrect `gt=1`. A single test at `1` catches the mistake.

There is a second lesson from our project. All 27 schema tests passed even when the ORM accidentally told PostgreSQL to generate the price. Those tests never inspected the database mapping.

| Question | What to check |
|---|---|
| Did the code run? | Line coverage |
| Did we try both sides of the price rule? | Boundary cases |
| Will the database generate only the ID? | ORM mapping and database tests |

Before adding a test, ask “Which mistake would this catch that the existing tests miss?”

</details>

<a name="topic-18"></a>

## 🧪 Test isolation and pytest fixtures

### 18. What can go wrong if a test modifies a global dictionary?

<details>
<summary>Why does a test pass alone and fail in the suite?</summary>

**Two tests can change the same dictionary without realizing it.** Try this in Python.

```python
original = {"sku": "LAP-001", "price_minor": 45000}
first = original
second = original
first["sku"] = None
print(second["sku"])  # None
print(first is second)  # True
```

Assignment gave the same dictionary two more names. Now imagine the second test sets a negative price. It expects one error but gets two, because the first test left the SKU invalid.

This is **test order dependence**. The result depends on which test ran first.

</details>

### 19. Would a helper function solve the problem?

<details>
<summary>Can one helper give two tests independent data?</summary>

**Yes, if it builds a fresh dictionary each time.** Here is a helper you can run twice.

```python
def make_product_payload():
    return {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}
```

```python
first = make_product_payload()
second = make_product_payload()
first["price_minor"] = -100
print(second["price_minor"])  # 45000
print(first is second)  # False
```

The dictionary is created inside the function. Changing one product leaves the other alone. A helper is useful even inside one test when you need two independent products.

</details>

### 20. When is a pytest fixture useful if a helper already works?

<details>
<summary>Where does the test argument come from?</summary>

**A fixture is a function that pytest runs to prepare something a test needs.** A helper works well for building data. A fixture also lets pytest decide when to prepare it, share it and clean it up.

```python
@pytest.fixture
def valid_product_payload():
    return {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}


def test_product_create_accepts_minimum_valid_price(valid_product_payload):
    valid_product_payload["price_minor"] = 1
    product = ProductCreate(**valid_product_payload)
    assert product.price_minor == 1
```

Notice the matching names. The test asks for `valid_product_payload` in its argument list. Pytest finds the fixture, calls it and passes the returned dictionary to the test. This is **dependency injection** in a small example.

The test only has to show what makes this case special. Here, the price is one paisa.

</details>

<a name="topic-21"></a>

## 🧪 Fixture scope and cleanup

### 21. Why does our function-scoped fixture prevent data leakage?

<details>
<summary>Trace two consecutive test cases</summary>

**Each case starts with a fresh dictionary.** Two things work together. Function scope makes pytest call our fixture for each case, and the dictionary inside the function creates a new object on every call.

| Case | Starting name | Change | Error field |
|---|---|---|---|
| `null-name` | Laptop | Set name to `None` | `name` |
| `empty-sku` | Laptop | Set SKU to `""` | `sku` |

The second case starts with Laptop even though the previous case cleared the name. In our 16-case experiment, all tests passed in both execution orders.

Within a single test, pytest reuses the same fixture result if that test and another fixture both ask for it.

</details>

### 22. Does function scope guarantee isolation if the fixture returns a global dictionary?

<details>
<summary>What if the fixture returns a global dictionary?</summary>

**Calling a function again does not guarantee a new object.** Predict what the second test receives here.

```python
GLOBAL_PAYLOAD = {"name": "Laptop", "sku": "LAP-001", "price_minor": 45000}


@pytest.fixture
def valid_product_payload():
    return GLOBAL_PAYLOAD
```

If one test changes the SKU to `None`, the next call returns the same dictionary with the invalid SKU. Pytest called the fixture again exactly as requested.

**Remember the two decisions.** Scope controls when the fixture runs. Its body controls which object it returns. Build the dictionary inside the function to keep these tests independent.

</details>

### 23. When should I choose module or session scope?

<details>
<summary>Should every test start a new PostgreSQL server?</summary>

**Scope tells pytest how long to keep a fixture result.** Choose the shortest lifetime that gives the reuse you need.

| Scope | Example | Why it fits |
|---|---|---|
| Function | Product payload | Each case changes its own dictionary. |
| Module | A large read-only catalogue loaded by one test file | Tests in that file can reuse the parsed data. |
| Session | A temporary PostgreSQL server for the test suite | Starting the server is expensive. Keep each test's data isolated separately. |

Imagine 100 tests and a server that takes five seconds to start. Starting a fresh server for each test costs about 500 seconds of startup time. One server for the session costs about five seconds in a single test process.

The rows still need isolation. If one test inserts `LAP-001`, another should be able to use that SKU. One approach is to undo each test's writes by rolling back its transaction, provided every write used that transaction.

</details>

### 24. How do `return` and `yield` differ inside a fixture?

<details>
<summary>Who closes the connection when an assertion fails?</summary>

**Use `return` when you only need to provide a value. Use `yield` when you also want to run cleanup in the same fixture.** A dictionary needs no special cleanup. An open connection does.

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

This small demonstration uses SQLite, which comes with Python. Our capstone database is PostgreSQL.

1. Before `yield`, the fixture opens a connection.
2. At `yield`, pytest gives the connection to the test.
3. After the test, pytest resumes the fixture. The `finally` block closes the connection even if an assertion failed.

If we changed the scope to `module`, cleanup would wait until the tests in that module finished.

</details>

<a name="topic-25"></a>

## 🛠️ Ruff, pre-commit and GitHub Actions

### 25. What is the difference between a formatter and a linter?

<details>
<summary>Why can formatting pass while linting fails?</summary>

**A formatter arranges the code. A linter checks rules that can point to mistakes.** Ruff can do both jobs.

```python
def total(price, quantity):
    return price * quantiy
```

The formatter adds a space after the comma. The spelling error `quantiy` remains. The linter flags that name because the argument is called `quantity`.

We saw another example in our model. Ruff liked the layout, but its import-sorting rule `I001` asked us to move `CheckConstraint` before `Identity`. Neither check tests whether PostgreSQL should generate a price. That needs a behaviour test.

</details>

### 26. Why does pre-commit stop a commit after fixing the code?

<details>
<summary>Follow a file from git add to the next commit</summary>

**Git commits the version you staged.** Staging means selecting the changes for your next commit. A hook can edit the file on disk after you have made that selection.

| Moment | Staged version | File on disk |
|---|---|---|
| After `git add` | `price=100` | `price=100` |
| After Ruff edits it | `price=100` | `price = 100` |
| After you stage the fix | `price = 100` | `price = 100` |

Pre-commit pauses so you can review the edits with `git diff`. Stage the changes you want and use `git diff --staged` to inspect the proposed commit. Then retry the commit.

If your only change was a formatting experiment, Ruff may have restored the original file. After staging, there may be nothing left to commit.

</details>

### 27. Why run GitHub Actions when we have local hooks?

<details>
<summary>A teammate makes a fresh clone. What still runs?</summary>

**Local hooks help the developer immediately. GitHub Actions checks the code that actually reached GitHub.** Running those shared checks automatically is one part of continuous integration, or CI.

Imagine a teammate clones the repository and forgets to install their hook. They push a file containing an unused import. Git accepts the commit locally. The [Stage 1 workflow](../../.github/workflows/stage-1-ruff.yml) can still flag it on GitHub.

Our workflow runs Ruff lint and formatting checks on relevant pushes and pull requests. It reports errors without editing files. Running pytest and requiring green checks before merging are separate settings.

</details>

### 28. How do `uv tool install pre-commit` and `pre-commit install` differ?

<details>
<summary>Why did Windows say pre-commit was unrecognized?</summary>

**Installing the program and connecting it to Git are two steps.** Think of the first as “Can my terminal run this command?” and the second as “Will Git call it for me?”

| Command | What it does | When to run it |
|---|---|---|
| `uv tool install pre-commit` | Installs the command-line tool for my user environment | Once per environment |
| `pre-commit install` | Registers the Git hook in the current clone | Once per clone |
| `pre-commit run --all-files` | Runs the hooks now on all matching tracked files | Whenever I want a full check |

When Windows could not find `pre-commit`, reopening VS Code let the terminal read the updated PATH, the list of directories searched for commands. Check `pre-commit --version` first. Then run `pre-commit install` inside the clone.

The [hook configuration](../../.pre-commit-config.yaml) filters files to Stage 1 Python code. Even `--all-files` respects that filter.

</details>

<a name="topic-29"></a>

## 📦 Request fields and response serialization

### 29. How does a missing field differ from a null field?

<details>
<summary>Remove a key, set it to None, then try an empty string</summary>

**A missing field has no key. A null field has a key whose value is explicitly set to `null` in JSON.** Python reads that marker as `None`. An empty string is a third case.

| Change to a valid product payload | Pydantic result |
|---|---|
| `del payload["name"]` | `missing` |
| `payload["name"] = None` | `string_type` |
| `payload["name"] = ""` | `string_too_short` |

Start each row with a fresh valid dictionary. The first error asks “Did the caller supply a name?” The other two ask “Did they supply a usable string?”

This matters for a future partial update. Omitting a description might mean “keep the old description”. Sending `null` might mean “clear it”, if the API allows that. A field can be required and still accept null.

</details>

### 30. Why reject a client-supplied database ID during product creation?

<details>
<summary>Who chooses 101 when a new product is saved?</summary>

**Our database assigns the internal ID. The client supplies the business code, or SKU.** These identifiers have different jobs.

Imagine a seller copies a product to create a second one. They change the SKU to `LAP-002` but accidentally leave `id=101` in the form. The old product already has ID 101.

`ProductCreate` rejects the extra field with `extra_forbidden`. The client removes the ID and retries. After a successful insert, `ProductResponse` includes the generated ID so the client can retrieve the new product.

</details>

### 31. How do `dict.pop()` and `del` differ?

<details>
<summary>What is left in the dictionary, and what comes back?</summary>

**Both operations remove a key. Use `pop` when you want to keep the removed value.**

```python
first = {"name": "Laptop", "sku": "LAP-001"}
second = first.copy()

del first["sku"]
removed = second.pop("sku")

print(first == second)  # True
print(removed)  # LAP-001
print(second.pop("sku", "absent"))  # absent
```

By the last line the SKU is already gone. The second argument tells `pop` what to return in that situation. Without a default, both operations raise `KeyError` for an absent key.

In our missing-field test, `payload.pop(field_name)` intentionally has no default. That way a typo in a test case is caught immediately.

</details>

### 32. Why test a response schema when our application generates the data?

<details>
<summary>What breaks if the response loses its ID?</summary>

**The client depends on the data it receives.** A test that only checks what the user sends cannot catch every mistake in the response.

Imagine the UI creates a product, then builds a link to `/products/101` using the returned ID. If the response has a name and price but no ID, the UI cannot build that link.

Our response test passes a valid product dictionary without an ID to `ProductResponse`. The expected error is `missing` at `("id",)`. If someone makes the ID optional, that test fails.

A later endpoint test should also check the actual HTTP status and JSON body. A model test alone cannot tell us what FastAPI sent.

</details>

### 33. When should we compare the full output of `model_dump()`?

<details>
<summary>Compare the model, a dictionary and a JSON string</summary>

**`model_dump()` turns this Pydantic object into a Python dictionary.** That makes it easy to check all the fields we promise to return.

```python
product = ProductResponse(id=101, **payload)
print(product.sku)  # LAP-001
print(product.model_dump()["sku"])  # LAP-001
print(type(product.model_dump_json()))  # <class 'str'>
```

The first line of output reads an attribute. The second looks up a dictionary key. The third shows that the JSON version is text.

```python
def test_product_response_accepts_valid_input(valid_product_payload):
    product = ProductResponse(id=101, **valid_product_payload)
    actual = product.model_dump()

    assert actual == {"id": 101, **valid_product_payload}
    assert type(actual["id"]) is int
    assert type(actual["price_minor"]) is int
```

`**valid_product_payload` copies the fixture's fields into the expected dictionary. This works because the fixture already contains clean values. For an input like `" lap-001 "`, write the expected normalized value explicitly.

An exact comparison catches an unexpected field such as `internal_cost`. Keep the type checks because `45000.0 == 45000`. When extra fields are allowed, check only the promised fields. That is also why Q9 skips Pydantic's documentation URL.

</details>

<a name="topic-34"></a>

## 🗃️ Repository design and persistence

### 34. Why keep database queries out of our FastAPI endpoints?

<details>
<summary>What happens when a CSV import also needs to create products?</summary>

**Keep the steps for creating a product in one place so every caller can reuse them.** Imagine we already have a FastAPI route. Tomorrow someone asks us to import 500 products from a spreadsheet.

| Part | Job in this example |
|---|---|
| Router | Read the HTTP request and send the HTTP response. |
| Service | Apply the rule that an existing SKU cannot be created again. |
| Repository | Run the query or insert and report what happened. |

The importer can call the same service as the router. If it finds a duplicate, the router can send HTTP 409 while the importer reports “Duplicate SKU on row 12”. Neither caller needs to know how we query PostgreSQL.

</details>

### 35. Who decides what happens when a SKU already exists?

<details>
<summary>Two requests try to create LAP-001 at the same time</summary>

**The service decides what a duplicate means. PostgreSQL guarantees uniqueness even when requests overlap.**

Imagine relying only on a query that checks whether the SKU exists.

| Step | Request A | Request B |
|---|---|---|
| 1 | Looks up LAP-001 and finds nothing | |
| 2 | | Also finds nothing |
| 3 | Inserts LAP-001 and commits | |
| 4 | | Tries to insert LAP-001 |

Both lookups were correct when they ran. Without `UNIQUE (sku)`, both inserts could succeed. With it, PostgreSQL rejects B.

The code managing the transaction must roll it back after the failure. Identify the specific SKU uniqueness violation before reporting a duplicate. The service can then report “Product already exists” and the router can return HTTP 409. A failed price check is a different problem.

</details>

### 36. Should the repository raise HTTP 404 when it finds no product?

<details>
<summary>The same lookup can mean “missing” or “available”</summary>

**Let the repository report what it found.** For example, `find_by_sku("LAP-001")` could return `None` when the query ran successfully and found no row.

- During a product lookup, the service reports a missing product and the router sends HTTP 404.
- During creation, that same result means we can try inserting the product.

If the repository raised HTTP 404 immediately, the creation path would have to catch an HTTP error to handle a normal situation.

A database connection failure is different. We never learned whether the product exists, so returning `None` would be misleading.

</details>

### 37. How do a Pydantic schema and a SQLAlchemy ORM model differ?

<details>
<summary>Follow one product from the request to a database row</summary>

**A Pydantic schema describes the data we accept or return. An ORM model tells SQLAlchemy how a Python object corresponds to a database row.** ORM stands for object-relational mapping.

```python
from app.models.product import Product

request = ProductCreate(name="Laptop", sku=" lap-001 ", price_minor=45000)
row = Product(**request.model_dump())
print(row.sku)  # LAP-001
print(row.id)  # None
```

`ProductCreate` cleaned the SKU. `model_dump()` gave us a dictionary, and `**` passed its fields to `Product`. So far we only have Python objects.

When a SQLAlchemy session sends the insert to PostgreSQL, the database generates the ID. We can then include that ID in `ProductResponse`. This is why the request can omit a field that the response requires.

</details>

<a name="topic-38"></a>

## 🗄️ Designing the PostgreSQL products table

The model defines the ID, name, SKU and price. It also defines two timestamp columns. We use the intended spelling `updated_at` in these examples. We assume one currency and case-insensitive SKU matching.

### 38. Should the primary key be an integer or a UUID?

<details>
<summary>Would changing product 101 to a long random ID make it private?</summary>

**A generated integer fits our project because one database can assign all the IDs.** For example, two products might get `101` and `102`. These IDs are compact and easy to read in logs.

A UUID is a larger identifier that can be generated independently. Imagine two warehouses creating products offline. If each starts numbering at 1, their IDs can collide when we combine the data. Random UUIDs make such collisions extremely unlikely.

A random UUID also makes guessing the next ID harder. Anyone who obtains a valid ID could still request it. The application must check whether that caller may access the product, whichever ID type we choose.

</details>

### 39. Should product names and SKUs use TEXT or VARCHAR?

<details>
<summary>Can both types store LAP-001?</summary>

**Yes. The question is whether we need a maximum length.** PostgreSQL can store letters, numbers and hyphens in both types.

| Column type | What happens with `LAP-001`? |
|---|---|
| `TEXT` | Accepted |
| `VARCHAR(7)` | Accepted because it has seven characters |
| `VARCHAR(6)` | An ordinary insert fails because it is too long |

We chose `TEXT` for `name` and `sku` because we have no agreed length limit. If a future warehouse system accepts only 32 characters, we can enforce that rule in both the API and the database. PostgreSQL has no general speed advantage for `VARCHAR(n)` over `TEXT`.

</details>

### 40. How should we choose a type for price_minor?

<details>
<summary>How much money does 45000 actually represent?</summary>

**Choose a type that can hold the largest price for one product in the smallest currency unit.** Here we assume rupees and paise. ₹450.00 becomes 45,000 paise, so the stored value is `45000`.

| PostgreSQL type | What it means for this price |
|---|---|
| `INTEGER` | Exact whole paise, up to 2,147,483,647 paise or ₹2,14,74,836.47 |
| `BIGINT` | Exact whole paise with a much larger range. We use this. |
| `NUMERIC(12,2)` | Can store an exact rupee amount like `450.25` if we choose a decimal design |
| `FLOAT` | Approximate. Some decimal amounts such as 0.1 cannot be represented exactly. |

A million products priced at ₹450 each still need only `45000` in each row. The row count is a separate question.

Python integers can exceed the `BIGINT` maximum of `9223372036854775807`. Our current `gt=0` checks only the lower bound. Test the upper limit too if the API must catch overflow before insertion.

</details>

### 41. Why add a database CHECK if Pydantic validates positive prices?

<details>
<summary>What if a script imports a free product?</summary>

**Pydantic checks inputs that go through our schema. A database constraint checks writes from every client.** Imagine a script runs this SQL directly against the proposed table.

```sql
INSERT INTO products (name, sku, price_minor)
VALUES ('Laptop', 'LAP-001', 0);
```

The script never created a `ProductCreate` object. PostgreSQL evaluates `0 > 0`, gets false and rejects the row. Without the database check, the zero price could be stored.

We still want Pydantic so an API caller gets a useful field error before we try to insert anything.

</details>

### 42. Who should maintain created_at and updated_at?

<details>
<summary>A product was edited at 11 AM. Why does its update time still say 10 AM?</summary>

**A default supplies a starting value. We need another action to refresh it on an update.** Here is the behaviour we want.

| Operation | `created_at` | `updated_at` |
|---|---|---|
| Insert at 10 AM | 10 AM | 10 AM |
| Change the price at 11 AM | 10 AM | 11 AM |

For multiple writers, we can use PostgreSQL `TIMESTAMPTZ` columns with `NOT NULL DEFAULT statement_timestamp()`. When an insert omits those fields, PostgreSQL supplies both times. On update, a `BEFORE UPDATE` trigger can set `NEW.updated_at` automatically for each changed row. Leave `created_at` alone.

Why that function? If a transaction begins at 10 AM and runs an update at 11 AM, `now()` still reports the transaction start. `statement_timestamp()` reports when the update statement started.

Python can also set the times if every writer follows the same code path. The model includes insert defaults. Automatic refresh on update is still a proposed change.

</details>

### 43. Does a unique SKU need another index?

<details>
<summary>Will another index speed up a lookup by SKU?</summary>

**PostgreSQL already builds a unique index when it creates the SKU uniqueness constraint.** An index helps PostgreSQL find a value without reading every row.

```sql
SELECT id FROM products WHERE sku = 'LAP-001';
```

PostgreSQL can use the existing index for this lookup. It also uses the index to detect duplicate keys. A second identical index takes space and adds work on writes.

A query on a different expression, such as `lower(sku)`, is a separate case. Check the query plan before adding an index. Q61 explains why the Python view can still show an empty set.

</details>

Further reading includes [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html), [numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html), [character types](https://www.postgresql.org/docs/current/datatype-character.html), [timestamp functions](https://www.postgresql.org/docs/current/functions-datetime.html) and [OWASP object access checks](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html).

### 44. How should we handle case-insensitive SKUs?

<details>
<summary>Should lap-001 and LAP-001 create two products?</summary>

**We treat them as the same SKU and store one uppercase spelling.** Assume the first product already exists as `LAP-001`.

| Input | What happens |
|---|---|
| API receives `" lap-001 "` | `ProductCreate` strips spaces and uppercases the value. |
| Another insert tries `LAP-001` | The unique constraint rejects the duplicate. |
| Direct SQL tries `lap-001` | The format check rejects lowercase input even for a new SKU. |

Use the same cleanup for future lookups. Otherwise a search for `lap-001` could miss the row stored as `LAP-001`. Our response schema expects the stored spelling and does not uppercase the SKU itself.

</details>

<a name="topic-45"></a>

## 🧩 Pydantic field validators and SKU normalization

### 45. Why avoid setting str_to_upper=True on the whole model?

<details>
<summary>What would happen to the name MacBook Pro?</summary>

**Only the SKU needs uppercase letters.** A model-wide `str_to_upper=True` would also change how the customer sees the name.

```python
product = ProductCreate(name="MacBook Pro", sku="mb-01", price_minor=45000)
print(product.name)  # MacBook Pro
print(product.sku)  # MB-01
```

A global setting would produce `MACBOOK PRO`. Using `@field_validator("sku")` limits the change to the field that needs it. Shared settings still make sense when the same rule applies to every string, as with trimming our surrounding spaces.

</details>

### 46. Why is application-level SKU normalization insufficient for database integrity?

<details>
<summary>Can a direct import create a second spelling of an existing SKU?</summary>

**Yes, if the only cleanup lives in Python and the database compares text case-sensitively.** Suppose `LAP-001` already exists. A spreadsheet importer writes `lap-001` directly.

With ordinary case-sensitive uniqueness alone, the two strings compare as different. The importer has bypassed the Python validator, so we could end up with two rows for one product.

Our format check requires the uppercase spelling. Once every stored SKU follows that rule, `UNIQUE (sku)` can catch repeated spellings. Each constraint solves a different part of the problem.

</details>

### 47. How do normalization and validation differ?

<details>
<summary>Which step changes the value and which step decides whether it is allowed?</summary>

**Normalization puts input into a consistent form. Validation checks whether a value is acceptable.**

| Input | Step | Result |
|---|---|---|
| `" lap-001 "` | Trim surrounding spaces | `"lap-001"` |
| `"lap-001"` | Check minimum length | Passes |
| `"lap-001"` | Convert to uppercase | `"LAP-001"` |

Try the same steps with `"   "`. Trimming produces `""`. The minimum length check fails, so the uppercase step never runs.

Pydantic calls our function a field validator even though the work we do inside it is normalization.

</details>

### 48. Why use @classmethod on normalize_sku?

<details>
<summary>What is cls when the product has not been built yet?</summary>

**A class method receives the class as its first argument.** During field validation we are still checking the pieces needed to build a product. We can work with the SKU before a finished object exists.

```python
from pydantic import field_validator


# Inside ProductCreate
@field_validator("sku")
@classmethod
def normalize_sku(cls, value: str) -> str:
    return value.upper()
```

When validating `"lap-001"`, `cls` refers to `ProductCreate` and `value` is `"lap-001"`. We only need `value` here. An instance method would expect `self`, a particular product. The explicit decorator also makes the calling convention clear to type checkers.

</details>

### 49. How do before and after field validators differ?

<details>
<summary>Would it be safe to call upper() immediately?</summary>

**A before validator receives raw input. An after validator runs once Pydantic has checked the field type and field constraints.** Our SKU validator uses the default `after` mode.

| Raw input | A before validator would see | What our after validator sees |
|---|---|---|
| `" lap-001 "` | The original string with spaces | `"lap-001"` |
| `None` | `None` | Never runs. The string check fails. |
| `"   "` | Three spaces | Never runs. The trimmed string is too short. |

Calling `None.upper()` would raise an attribute error. Using `after` lets us safely call `value.upper()` on a string. Use `before` when you need the original input, for example to reject surrounding spaces before trimming hides them.

</details>

<a name="topic-50"></a>

## 🗄️ SQLAlchemy declarative mapping

### 50. Why use a common Base for related ORM models?

<details>
<summary>How would an order item find the products table?</summary>

**A shared Base gives related models a common place to register their tables and mappings.** Imagine adding an `OrderItem` whose `product_id` refers to `products.id`.

- `Base.metadata` holds table definitions. SQLAlchemy can look for `products` there when resolving the reference.
- `Base.registry` keeps track of how Python classes such as `Product` map to those tables.

With independent bases, each normally gets a separate collection. The order item might be looking for `products` in a collection that contains only `order_items`.

A shared collection also lets a migration tool such as Alembic compare our imported table definitions with the database. Remember to import the models first, as Q54 shows.

</details>

### 51. How does metadata differ from a record?

<details>
<summary>Would adding a second product change the table definition?</summary>

**Metadata describes what a row can contain. A record contains the values for one row.**

| Column | Metadata | Example record A | Example record B |
|---|---|---|---|
| `id` | `BIGINT`, primary key | 101 | 102 |
| `sku` | Required, unique text | LAP-001 | LAP-002 |
| `price_minor` | Positive `BIGINT` | 45000 | 52000 |

Changing the first price to 46000 updates a record. Adding a column called `description` changes the structure.

```python
from app.models.product import Product

print(Product.__table__.c.price_minor.type)  # BIGINT
```

Here `.c` gives us the collection of columns. We can read a column's type even when no products have ever been inserted.

</details>

### 52. Does defining a declarative ORM model create a PostgreSQL table?

<details>
<summary>Did printing CREATE TABLE send anything to PostgreSQL?</summary>

**No. Defining the class prepares a table description in Python. Compiling it gives you SQL text.** Try this without opening a database connection.

```python
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable
from app.models.product import Product

statement = CreateTable(Product.__table__)
print(statement.compile(dialect=postgresql.dialect()))
```

The dialect tells SQLAlchemy which database's SQL syntax to use. Seeing `CREATE TABLE products` means we can generate a statement. PostgreSQL has yet to receive it.

To create the physical table we must execute the SQL against a database, for example by applying a migration. A migration is a versioned change to the database structure. `Base.metadata.create_all(engine)` can create missing tables in a disposable database, but it will not update an existing table to match later edits.

</details>

### 53. Why keep models and schemas separate?

<details>
<summary>Where would you add an internal purchase cost?</summary>

**Keep the rules for storing products separate from the fields clients may send and receive.** Suppose the business wants to track what we paid a supplier.

| File | Decision |
|---|---|
| [app/models/product.py](app/models/product.py) | Add a column for the cost and prepare a database migration. |
| [app/schemas/products.py](app/schemas/products.py) | Keep that field out of public `ProductCreate` and `ProductResponse`. |

Now a customer can still submit a name, SKU and price. The application can store the supplier cost internally and return only the public fields. Build the response from those fields explicitly because our schema forbids extras.

The reverse also happens. We can change an API field's public spelling without renaming a database column.

</details>

<a name="topic-54"></a>

## 🔍 Inspecting the first Product mapping

### 54. Why did importing Product change Base.metadata.tables?

<details>
<summary>Why did an empty list become ['products']?</summary>

**Importing the module runs the Product class definition. SQLAlchemy recognizes that the class inherits from Base and registers the mapping.** Start a fresh Python session for this experiment.

```python
from app.db.base import Base

print(list(Base.metadata.tables))  # []
print(list(Base.registry.mappers))  # []

from app.models.product import Product

print(list(Base.metadata.tables))  # ['products']
print([m.class_.__name__ for m in Base.registry.mappers])  # ['Product']
```

The first list contains the database table name. The second shows the mapped Python class name. The `id` declaration contributes one column. The class definition is what connects the whole table to `Base`.

If the first list already contains `products`, another import may have loaded the module earlier. Clearing the terminal leaves the running Python process intact.

</details>

### 55. Why specify both Mapped[int] and BigInteger?

<details>
<summary>Why does Python say int while the SQL says BIGINT?</summary>

**The two names answer different questions.** What kind of value will Python code use? How much space and range should PostgreSQL give it?

```python
from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column

# Inside Product
price_minor: Mapped[int] = mapped_column(BigInteger)
```

`Mapped[int]` tells SQLAlchemy and type checkers that the mapped attribute holds a Python integer. `BigInteger` tells SQLAlchemy to generate `BIGINT` for PostgreSQL.

Take `3000000000` paise. Python can store it as an `int`. A PostgreSQL `INTEGER` tops out at `2147483647`, so the insert would fail there. A `BIGINT` can hold it. This is why the explicit database type matters.

</details>

### 56. Why is the primary key non-nullable?

<details>
<summary>Who makes the ID required and who creates the number?</summary>

**A primary key must identify every row uniquely. PostgreSQL therefore requires a value for it.** Generating that value is a separate job.

```python
from app.models.product import Product

for column in Product.__table__.columns:
    print(column.name, column.primary_key, column.nullable, column.identity)
```

For `id` you should see `True False Identity(always=True)`. Read that as “this is the key, it cannot be null, and PostgreSQL generates it”.

For `price_minor` you should see `False False None`. The last `None` means there is no identity generator. The price is still required.

This inspection catches a mistake our schema tests missed. Putting `Identity(always=True)` on the price would make PostgreSQL generate numbers for a value the customer request already supplies.

</details>

### 57. What does Product.__table__ represent?

<details>
<summary>Why does printing a whole Table object show only products?</summary>

**`Product.__table__` is a SQLAlchemy Table object. Printing it uses a short text representation.** Compare the name with the information you can ask the object for.

```python
from app.db.base import Base
from app.models.product import Product

table = Product.__table__
print(table)  # products
print(type(table).__name__)  # Table
print(table.name)  # products
print(table.columns.keys())  # Check the spelling of both timestamp columns here.
print(table is Base.metadata.tables["products"])  # True
```

`Product.__tablename__` supplies the name string. The object also knows about types, keys and constraints. The last line uses `is` to prove that both routes lead to the very same Python object.

</details>

<a name="topic-58"></a>

## 🗃️ Nullability, uniqueness and indexes

### 58. How do nullable=False and unique=True differ?

<details>
<summary>Can two products share a name? Can they share a SKU?</summary>

**`nullable=False` asks “must a value be present?” and `unique=True` asks “may that value appear again?”** Suppose the database already has a product named Laptop with SKU LAP-001.

| New name | New SKU | Result with a valid price |
|---|---|---|
| Laptop | LAP-002 | Allowed. Product names may repeat. |
| Tablet | LAP-001 | Rejected. The SKU is already in use. |
| SQL `NULL` | TAB-001 | Rejected. A name is required. |
| Tablet | SQL `NULL` | Rejected. A SKU is required. |

You can require a value, prevent duplicates, or do both. Our SKU column does both. The name column only requires a value and checks that it is not blank.

</details>

### 59. Why does Mapped[str] imply a non-nullable column?

<details>
<summary>Why did removing nullable=False leave the SQL unchanged?</summary>

**SQLAlchemy uses the type annotation to infer whether a missing value is allowed.** For ordinary columns with no explicit setting, it looks for `None` in the mapped type.

```python
from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

# Example attributes inside a mapped class
name: Mapped[str] = mapped_column(Text)
description: Mapped[str | None] = mapped_column(Text)
```

The first annotation promises a string, so the generated column is `TEXT NOT NULL`. The second allows a string or `None`, so SQLAlchemy allows SQL `NULL`.

An explicit `nullable=` setting overrides this inference. Check the result with `print(Product.__table__.c.name.nullable)`. You saw `False` because removing the explicit argument left `Mapped[str]` in place.

</details>

### 60. Can a nullable column also be unique?

<details>
<summary>Can two products both be waiting for a supplier code?</summary>

**Yes. PostgreSQL normally allows multiple nulls in a unique column.** Imagine an optional supplier code that must be unique once assigned.

| Attempt | Supplier code | Result |
|---|---|---|
| First product | `NULL` | Accepted |
| Second product | `NULL` | Also accepted |
| Third product | SUP-01 | Accepted |
| Fourth product | SUP-01 | Duplicate rejected |

By default, PostgreSQL treats nulls as distinct for this rule. `UNIQUE NULLS NOT DISTINCT` can limit a single such column to one null in PostgreSQL 15 and later.

Our actual SKU also has `NOT NULL`, so even the first null would fail.

</details>

### 61. Why can Product.__table__.indexes be empty with a unique SKU?

<details>
<summary>Where is UNIQUE (sku) hiding when indexes prints set()?</summary>

**SQLAlchemy records `unique=True` as a unique constraint on this column. PostgreSQL builds an index to enforce that constraint when it creates the table.** Look in both Python collections.

```python
from sqlalchemy import UniqueConstraint
from app.models.product import Product

table = Product.__table__
print(table.indexes)  # set()
for rule in table.constraints:
    if isinstance(rule, UniqueConstraint):
        print(rule.columns.keys())  # ['sku']
```

`set()` means this mapping contains no separate `Index` object. The second output tells you which column must be unique. That explains why your compiled SQL still contained `UNIQUE (sku)`.

After the migration, you can inspect the actual database indexes with this query.

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = current_schema() AND tablename = 'products';
```

Look for the unique index on `sku` before considering another one.

</details>

### 62. Does NOT NULL reject empty or whitespace-only text?

<details>
<summary>What is left after trimming a string of spaces?</summary>

**`NOT NULL` only rejects SQL `NULL`. Even a string containing zero characters is a value.** Here is how the two name rules work together.

| Input | Passes `NOT NULL`? | Result with our name check too |
|---|---|---|
| `NULL` | No | Rejected |
| `''` | Yes | Rejected |
| `'   '` | Yes | Rejected |
| `' Laptop '` | Yes | Accepted, stored with its spaces if inserted directly |

`btrim(name) <> ''` means “remove spaces from both ends for this comparison and check that something remains”. The operator `<>` means “is different from”.

One edge case matters. PostgreSQL's default `btrim` removes ordinary spaces. A tab-only name can pass the SQL check even though our schema strips tabs. Include tabs and newlines in database tests if we want the same rule on both paths.

</details>

For more detail, see [SQLAlchemy annotated mapping](https://docs.sqlalchemy.org/en/20/orm/declarative_tables.html), [SQLAlchemy column metadata](https://docs.sqlalchemy.org/en/20/core/metadata.html), [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html).

<a name="topic-63"></a>

## 🛡️ Product table constraints

### 63. What does __table_args__ do in SQLAlchemy?

<details>
<summary>How did the three named checks get into CREATE TABLE?</summary>

**`__table_args__` passes extra instructions to the SQLAlchemy Table being built for a class.** Our [Product model](app/models/product.py) groups three `CheckConstraint` objects in a tuple. Here is a shortened example with one rule.

```python
from sqlalchemy import CheckConstraint

# Inside Product
__table_args__ = (
    CheckConstraint("price_minor > 0", name="ck_products_price_minor_positive"),
)
```

The comma makes the single item a tuple. In the real model, the other two items check the name and SKU. To see them without connecting to PostgreSQL, run this in Python.

```python
from sqlalchemy import CheckConstraint
from app.models.product import Product

for rule in Product.__table__.constraints:
    if isinstance(rule, CheckConstraint):
        print(rule.name, rule.sqltext)
```

Each line pairs a rule's name with its condition. The order can vary. You can also pass indexes and table options through `__table_args__`.

</details>

### 64. Why give constraints meaningful names?

<details>
<summary>Which input should you investigate after an import fails?</summary>

**A meaningful name tells you which rule failed without making you guess from the whole row.** Imagine an import fails on row 800.

| Reported constraint | What to inspect on row 800 |
|---|---|
| `ck_products_price_minor_positive` | Was the price zero or negative? |
| `ck_products_name_not_blank` | Was the name empty or made of spaces? |
| `ck_products_sku_format` | Was the SKU empty, lowercase or padded with spaces? |

If PostgreSQL reports `ck_products_sku_format`, start with the SKU. Application code can inspect the structured constraint name to choose a useful message without parsing a long error sentence.

Names also help during migrations. If we decide to allow free products, the migration can target the price rule without touching the other two.

</details>

### 65. How do column-level and table-level constraints differ?

<details>
<summary>Does a table-level check have to use every column?</summary>

**The distinction is where you declare the rule and which columns it can refer to.** Imagine adding a discounted price.

```sql
CREATE TABLE price_example (
    price_minor BIGINT NOT NULL CHECK (price_minor > 0),
    sale_price_minor BIGINT NOT NULL,
    CHECK (sale_price_minor <= price_minor)
);
```

The first check sits beside the column it describes. The second stands on its own and compares two columns in the same row. A regular price of 500 and a sale price of 600 would fail the second check.

A table-level check can also use just one column. Our `price_minor > 0` is declared in `__table_args__` and still checks one value in each row. “Table-level” does not mean scanning every other row.

</details>

### 66. Why keep NOT NULL alongside CHECK (price_minor > 0)?

<details>
<summary>Why does NULL get past a positive-price check?</summary>

**A PostgreSQL check rejects a row when its expression is false. A comparison with SQL `NULL` gives a third result called unknown.** You can see this without a products table.

```sql
SELECT 1 > 0 AS positive, 0 > 0 AS zero, NULL > 0 AS missing;
```

| Price | Result of `price_minor > 0` | With only `CHECK` | With `CHECK` and `NOT NULL` |
|---|---|---|---|
| 1 | True | Accepted | Accepted |
| 0 | False | Rejected | Rejected |
| -1 | False | Rejected | Rejected |
| `NULL` | Unknown | Accepted | Rejected |

Think of the missing price as “we do not know the amount”. PostgreSQL cannot conclude that the amount is zero or negative. `NOT NULL` closes that gap by requiring an amount in the first place.

</details>

### 67. Does CHECK (sku = upper(sku)) convert lowercase input to uppercase?

<details>
<summary>Follow lap-001 through Python and then through a direct insert</summary>

**No. A check compares values and accepts or rejects the row. It never rewrites the submitted SKU.** Look at what happens when the same input takes two different paths.

**Through the API schema**

```python
product = ProductCreate(name="Laptop", sku=" lap-001 ", price_minor=45000)
print(product.sku)  # LAP-001
```

Pydantic trims the spaces and our field validator returns the uppercase string. The application can now send `LAP-001` to PostgreSQL.

**Through direct SQL**

```sql
INSERT INTO products (name, sku, price_minor)
VALUES ('Laptop', 'lap-001', 45000);
```

Our full check is `sku <> '' AND sku = upper(btrim(sku))`. Assume an unused SKU and ordinary case-sensitive text comparison.

1. Is `'lap-001'` nonempty? Yes.
2. What does `upper(btrim('lap-001'))` produce? `'LAP-001'`.
3. Does the original `'lap-001'` equal `'LAP-001'`? No.

The insert fails with `ck_products_sku_format`. The uppercase value existed only during the comparison. To store it, the writer must actually supply it. A second insert of the same uppercase SKU would then be a uniqueness issue, as in Q35.

</details>

<a name="topic-68"></a>

## 🕒 Product timestamps

### 68. What is the difference between `default` and `server_default` in SQLAlchemy?

<details>
<summary>What happens if a teammate inserts a product directly from a SQL editor?</summary>

**Ask where the instruction to supply a missing value lives.** With `default`, SQLAlchemy supplies it when building or executing the insert. With `server_default`, SQLAlchemy puts a `DEFAULT` clause in the table definition for PostgreSQL to use.

Compare these alternatives for the same column.

| Setting | What happens when the insert omits the timestamp? |
|---|---|
| `default=lambda: datetime.now(timezone.utc)` | SQLAlchemy calls the Python function and sends the result. |
| `default=func.statement_timestamp()` | SQLAlchemy includes a SQL expression in the insert. PostgreSQL evaluates it. |
| `server_default=func.statement_timestamp()` | PostgreSQL uses the default defined on the table, even for direct SQL. |

The second row is easy to miss. PostgreSQL can calculate the time in both of the last two examples. The difference is whether a direct SQL writer also gets the default.

Try this with a fresh SKU after creating the table with our server defaults.

```sql
INSERT INTO products (name, sku, price_minor)
VALUES ('Laptop', 'TIME-001', 45000)
RETURNING *;
```

Both times should be filled in. With only SQLAlchemy-side defaults and the same required columns, the direct insert would fail. Explicitly passing SQL `NULL` also fails because the columns are `NOT NULL`. Omitting a field and sending null have different meanings, just as in Q29.

</details>

### 69. Why do we prefer timezone-aware timestamps?

<details>
<summary>Did the product get created at 10 AM or 4:30 AM?</summary>

**A timezone-aware timestamp identifies a specific moment even when people use different clocks to describe it.**

Imagine you create a product in India and a teammate checks the log in UTC.

| Display | What the clock shows on the same date |
|---|---|
| India | 10:00 AM +05:30 |
| UTC | 04:30 AM +00:00 |

Subtract five hours and thirty minutes from 10 AM. Both entries describe the same event. If a log just says “10 AM”, we need to know which time zone the writer assumed before we can compare it.

Our `DateTime(timezone=True)` produces PostgreSQL `TIMESTAMP WITH TIME ZONE`, also called `TIMESTAMPTZ`. PostgreSQL stores the instant internally in UTC and displays it using the session time zone. The original zone name, such as `Asia/Kolkata`, is not retained.

</details>

### 70. How do `now()` and `statement_timestamp()` differ in PostgreSQL?

<details>
<summary>Two products are inserted five minutes apart. Why might they show the same time?</summary>

**`now()` uses the transaction start. `statement_timestamp()` uses the start of the current statement.** A transaction groups commands so we can save them together or undo them together.

Suppose the client sends each command separately.

| Command | Time sent | `now()` | `statement_timestamp()` |
|---|---|---|---|
| Begin transaction | 10:00 | — | — |
| Insert laptop | 10:01 | 10:00 | 10:01 |
| Insert keyboard | 10:06 | 10:00 | 10:06 |

To try this, run each line separately in the same database session. Wait a few seconds between the two queries.

```sql
BEGIN;
SELECT now(), statement_timestamp();
SELECT now(), statement_timestamp();
ROLLBACK;
```

The first column stays fixed. The second advances. PostgreSQL uses the time it received the command, so sending the whole script as one message can hide the difference. A single insert that adds 100 rows also gives them the same statement time.

</details>

### 71. Will `server_default` automatically refresh `updated_at` when a price changes?

<details>
<summary>Predict the result before running the update</summary>

**No. An ordinary update leaves every column you omit unchanged.** Imagine Q68 inserted the laptop at 10 AM. At 11 AM, we change its price.

```sql
UPDATE products
SET price_minor = 52000
WHERE sku = 'TIME-001'
RETURNING *;
```

| Point in time | Price in paise | Created | Last updated |
|---|---|---|---|
| After insert | 45000 | 10 AM | 10 AM |
| After this update with only insert defaults | 52000 | 10 AM | 10 AM |
| Desired result with automatic refresh | 52000 | 10 AM | 11 AM |

The statement only sets the price. To refresh the timestamp, we need another instruction.

- A writer can explicitly include `updated_at = statement_timestamp()` in the update.
- SQLAlchemy's `onupdate=func.statement_timestamp()` can supply it for updates SQLAlchemy builds when the caller omits that column.
- A PostgreSQL `BEFORE UPDATE` trigger runs automatically for each affected row, including updates from a SQL editor. This fits our goal of covering multiple writers.

The trigger must be created in the database. Setting `server_onupdate` alone does not create one.

</details>

### 72. What can go wrong when multiple application servers generate their own timestamps?

<details>
<summary>How can a product appear to change before it was created?</summary>

**Two computers can disagree about the current time. This difference is called clock skew.** Imagine both servers use UTC, but server A is 30 seconds fast.

| Event | Actual UTC time | Time written by the server |
|---|---|---|
| Server A creates the laptop | 10:00:00 | 10:00:30 |
| Server B updates its price | 10:00:10 | 10:00:10 |

The update happened ten seconds later. The saved times make it look twenty seconds earlier. Sorting by those timestamps could put the events in the wrong order.

Using the same PostgreSQL server to generate both timestamps removes this difference between application clocks. Time zones and clock skew are separate issues. Even two clocks set to UTC can disagree.

A statement can also start first and finish last. If we need to know which change won during concurrent edits, a timestamp alone cannot prove commit order.

</details>

Further reading includes [SQLAlchemy defaults](https://docs.sqlalchemy.org/en/20/core/defaults.html), [PostgreSQL date and time types](https://www.postgresql.org/docs/current/datatype-datetime.html) and [PostgreSQL time functions](https://www.postgresql.org/docs/current/functions-datetime.html).

<a name="topic-73"></a>

## 🗃️ Why database migrations matter

Imagine we already have one million products. The business now wants every product to have a description. This is a practice scenario. Our current product model still has six columns.

### 73. Will editing the Product class automatically change PostgreSQL?

<details>
<summary>Python lists seven columns. Why does PostgreSQL still show six?</summary>

**Editing the model changes what the application expects. PostgreSQL changes when someone executes the corresponding SQL.**

Imagine adding this line inside `Product`.

```python
description: Mapped[str] = mapped_column(Text)
```

Start a new Python process and import the updated class. `Product.__table__.columns.keys()` will now include `description`. The database still has the original six columns. A query that tries to read `products.description` can fail because PostgreSQL cannot find it.

A **migration** is a versioned set of instructions for moving the database from one structure to another. Writing the migration and applying it are two separate steps. Plan the order so the column exists before deployed code tries to read it.

</details>

### 74. Can Base.metadata.create_all() add a column to an existing table?

<details>
<summary>What does “all” refer to?</summary>

**By default, `create_all()` checks which tables in the metadata are missing and creates those tables.** Each table keeps its own column definitions.

Suppose our metadata describes two tables.

| Table | State in PostgreSQL | What `create_all(engine)` does |
|---|---|---|
| `products` | Exists, missing `description` | Skips the existing table |
| `orders` | Does not exist | Creates it with the columns defined for orders |

The word “all” refers to the collection of tables. A column declared on `Product` belongs to `products` alone. The missing step is an `ALTER TABLE` statement to change the existing table.

This explains a common surprise. A test on an empty database sees the new column because it creates the whole table from scratch. An older database still needs the migration.

</details>

### 75. What happens if we add a required column without a default to one million existing rows?

<details>
<summary>Does PostgreSQL lose the products, or reject the change?</summary>

**PostgreSQL rejects the statement and the existing products remain intact.** Consider this attempted change.

```sql
ALTER TABLE products ADD COLUMN description TEXT NOT NULL;
```

What description should PostgreSQL give the first laptop? We supplied no default, so its new value would be `NULL`. That violates `NOT NULL`. Even one existing row is enough to cause this failure. An empty table would allow the change.

For a live application, separate the work into stages.

1. Add the column while allowing nulls.

   ```sql
   ALTER TABLE products ADD COLUMN description TEXT;
   ```

2. Update every application and importer that creates products to supply descriptions. Readers should tolerate missing descriptions during the transition.
3. Fill in descriptions for older products from an approved source such as a supplier catalogue. This is called a **backfill**. For a large table, process manageable batches and monitor progress.
4. Count how many products are still missing a description.

   ```sql
   SELECT count(*) FROM products WHERE description IS NULL;
   ```

5. Once the count is zero and all writers supply the field, enforce the rule.

   ```sql
   ALTER TABLE products ALTER COLUMN description SET NOT NULL;
   ```

PostgreSQL checks the data again when applying the constraint. Plan for locking on a busy table. Also remember Q62. An empty string can satisfy `NOT NULL` while leaving the customer with no useful description.

</details>

### 76. How do we keep development, testing and production databases consistent?

<details>
<summary>What if testing is one migration behind development?</summary>

**Commit the migration files to Git and apply the same reviewed revisions in each environment.** Alembic is a Python tool that runs those files in dependency order. A revision is one named step in the database history.

Imagine a release containing two revisions. A creates `products` and B adds the optional `description` column.

| Environment | Starting revision | Work needed to reach B |
|---|---|---|
| Development | B | None |
| Testing | A | Apply B |
| Empty practice database | No revision | Apply A, then B |

Alembic normally reads the current revision from `alembic_version` in each database. Once configured, `alembic current` shows the recorded revision. For a release with one latest revision, `alembic upgrade head` applies the missing steps up to that revision.

Use the same release in every environment, test the upgrade on populated data, then verify the resulting structure. A matching revision number alone cannot detect someone manually changing a column in a SQL editor.

</details>

### 77. What if we need to reverse a database change?

<details>
<summary>Can we undo the requirement without deleting a million descriptions?</summary>

**First decide what needs to be undone.** Suppose the business now says descriptions should be optional. We can keep every description and remove just the requirement.

```sql
ALTER TABLE products ALTER COLUMN description DROP NOT NULL;
```

Dropping the entire column would also remove the descriptions people have already written. Adding the column again later cannot recover that text.

In an Alembic revision, `upgrade()` describes the forward change and `downgrade()` describes how to step back. If the latest revision only made descriptions mandatory, its downgrade could simply remove `NOT NULL`.

In a linear history, `alembic downgrade -1` runs the current revision’s downgrade code to move back one revision. Read and test that code before using it. If it would discard data, consider a new migration that fixes the problem while preserving the values. A code rollback and a database rollback are separate decisions.

</details>

Further reading includes [SQLAlchemy metadata](https://docs.sqlalchemy.org/en/20/core/metadata.html), [PostgreSQL table changes](https://www.postgresql.org/docs/current/ddl-alter.html) and the [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html).

<a name="topic-78"></a>

## 🐘 PostgreSQL roles, ownership and connections

### 78. How does a PostgreSQL server differ from a database?

<details>
<summary>Why did we see four databases after starting just one Windows service?</summary>

**The server is the running software that accepts connections. Each database is a separate collection of schemas and data it manages.**

In our Windows setup, the service `postgresql-x64-17` was already running. The first `\l` in psql showed `postgres`, `template0` and `template1`. Creating `capstone_db` added a fourth database without starting another service. PostgreSQL uses the template databases as starting points when creating databases.

Try this in your capstone connection.

```sql
SELECT current_database(), current_user, current_schema(), inet_server_port();
```

| Result | Meaning |
|---|---|
| `capstone_db` | The database this session uses |
| `capstone_user` | The role whose permissions apply to the query |
| `public` | The first usable schema in the search path |
| `5432` | The server port this connection reached |

A PostgreSQL schema groups objects such as tables. For example, `public.products` means the table named `products` inside `public`. A Pydantic schema such as `ProductCreate` describes the fields our Python application accepts.

</details>

### 79. How do CREATE ROLE and CREATE USER differ?

<details>
<summary>Why did a role with a blank Attributes column still let us log in?</summary>

**Both commands create a PostgreSQL role. The default login setting differs.** These two commands are alternative ways to create the same login role. Choose one when setting up a fresh database server.

```sql
CREATE USER capstone_user;
-- Equivalent alternative
CREATE ROLE capstone_user LOGIN;
```

Without `LOGIN`, `CREATE ROLE` defaults to `NOLOGIN`. That is useful when we want a role that groups permissions for several people without anyone connecting directly as that role.

The `\du` display summarizes attributes. A blank entry for our role is normal. To see the actual login flag, run this read-only query.

```sql
SELECT rolname, rolcanlogin, rolcreatedb, rolsuper
FROM pg_roles
WHERE rolname = 'capstone_user';
```

Expect `t`, `f`, `f` for the three flags. The role can log in, cannot create databases on its own and is a regular role. Login still requires successful authentication and permission to connect to the selected database.

</details>

### 80. How can capstone_user own a database with NOCREATEDB?

<details>
<summary>Who ran the command and who received ownership?</summary>

**PostgreSQL checks the authority of the role running the command. The OWNER clause identifies who will own the result.** Look at the command we ran while connected as `postgres`.

```sql
CREATE DATABASE capstone_db OWNER capstone_user;
```

- `postgres` executed the command. As a superuser, it had permission to create the database and assign its owner.
- `capstone_user` received ownership. It never issued a request to create a database.

If `capstone_user` now tries to create another database on its own, `NOCREATEDB` still applies. Creating a table inside `capstone_db` involves a separate permission. Try checking all three facts in one query while connected as `capstone_user`.

```sql
SELECT
    r.rolcreatedb AS can_create_databases,
    d.datdba = r.oid AS owns_this_database,
    has_schema_privilege(current_user, 'public', 'CREATE') AS can_create_in_public
FROM pg_roles AS r
JOIN pg_database AS d ON d.datname = current_database()
WHERE r.rolname = current_user;
```

Expected result for our setup is `f | t | t`. The middle expression compares the database owner's internal ID with the current role's ID. The last result explains why Alembic can create tables in `public`.

</details>

### 81. Why should an application avoid superuser credentials?

<details>
<summary>Whose permissions apply when FastAPI runs a query?</summary>

**PostgreSQL checks the role used by the application connection.** Imagine a developer with no production database login accidentally ships code that tries to remove the products table.

If FastAPI connects as a superuser, PostgreSQL can allow that operation. If FastAPI connects as a role that only reads and writes rows and has no owner rights, PostgreSQL rejects the attempt to drop the table.

This is the principle of least privilege. Give the application only the operations it needs. A role allowed to update prices could still update the wrong rows, so tests and careful queries remain important.

Our local `capstone_user` owns the database. It is useful for learning migrations, but it has more power than a typical production API needs.

</details>

### 82. Do five databases on one server need five ports?

<details>
<summary>Which connection option changed when we switched databases?</summary>

**One server can serve all five databases through the same port.** Compare the two commands we ran in PowerShell.

```powershell
psql -h localhost -p 5432 -U postgres -d postgres
psql -h localhost -p 5432 -U capstone_user -d capstone_db
```

The host and port stayed the same. The `-d` option selects the database. The `-U` option selects the login role. We changed both because we wanted to test our new credentials.

Two independent server instances listening on the same host IP address normally need different TCP ports. With Docker, two containers can both listen on port 5432 internally while publishing different ports on the same host address.

</details>

### 83. How does a database owner differ from a superuser?

<details>
<summary>If I own the database, can I automatically read every table?</summary>

**A database and the tables inside it can have different owners.** Suppose `capstone_user` owns `capstone_db`, and a separate migration role creates `public.products` under its own name.

| Question | Answer in this example |
|---|---|
| Who owns the database? | `capstone_user` |
| Who normally owns the new table? | The migration role that created it |
| Does owning the database automatically grant SELECT on that table? | No. Check table privileges and role membership. |

A superuser can bypass ordinary permission checks throughout the PostgreSQL cluster. The role must still be able to log in to start a session directly.

On a fresh PostgreSQL 17 setup, `public` is normally owned by `pg_database_owner`. PostgreSQL treats the current database owner as a member of that role. This explains the successful check for permission to create objects in the schema in Q80. It gives us no guarantee about who owns a future table.

</details>

### 84. Why use separate roles for Alembic and FastAPI?

<details>
<summary>Should changing a laptop price require permission to change the table?</summary>

**Alembic changes the database structure during a deployment. FastAPI usually works with the rows during a request.** Imagine these two tasks once the products table exists.

| Task | Example SQL | Proposed role |
|---|---|---|
| Add a description column | `ALTER TABLE products ADD COLUMN description TEXT` | Migration role with table ownership rights |
| Update the price of one laptop | `UPDATE products SET price_minor = 52000 WHERE sku = 'LAP-001'` | Application role with the required read and update privileges |

The migration role can create and own tables and grant the application the privileges it needs. The application should have no way to assume the migration role. Keep the migration credentials available only to the deployment process.

If a request accidentally attempts to alter a table, the application role lacks permission. This separation also lets us rotate the application's password without changing the credentials used for deployments.

For the local exercise we created only `capstone_user`. The two-role setup is a future design.

</details>

Further reading includes [PostgreSQL role attributes](https://www.postgresql.org/docs/17/role-attributes.html), [database creation](https://www.postgresql.org/docs/17/sql-createdatabase.html), [predefined roles](https://www.postgresql.org/docs/17/predefined-roles.html) and [object privileges](https://www.postgresql.org/docs/17/ddl-priv.html).

<a name="topic-85"></a>

## 🐍 Python connections, credentials and pooling

### 85. Why install Psycopg if we already have SQLAlchemy?

<details>
<summary>Why could we print CREATE TABLE before we could connect to PostgreSQL?</summary>

**SQLAlchemy can produce PostgreSQL SQL in memory. To send it to a running server, it needs a driver such as Psycopg.**

Remember compiling `CreateTable(Product.__table__)`? Python printed the column definitions even before we installed PostgreSQL. Now imagine asking `SELECT current_database()`. Only a live connection can tell us which database we reached.

| Component | Job in our product example |
|---|---|
| SQLAlchemy ORM `Session` | Tracks changes to Python objects such as a product whose price we edited. Coordinates the transaction. |
| SQLAlchemy `Engine` | Manages access to connections through a pool and uses the PostgreSQL dialect to work with the driver. |
| Psycopg | Connects to PostgreSQL, sends commands and converts returned values into Python values. |
| PostgreSQL | Executes the SQL and enforces rules such as `price_minor > 0`. |

A driver connection opens a database session on the server. The Python `Session` class belongs to SQLAlchemy's ORM. These two uses of “session” describe different things. A direct Psycopg query needs no ORM object.

Try this in a local Python terminal with Psycopg 3 installed. Enter the password only at the hidden prompt.

```python
from getpass import getpass

import psycopg

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="capstone_db",
    user="capstone_user",
    password=getpass("Database password: "),
    connect_timeout=5,
) as conn:
    row = conn.execute("SELECT current_database(), current_user").fetchone()
    print(row)
```

Expect `('capstone_db', 'capstone_user')`. This query needs no product table. Leaving the block closes this direct connection. Q87 explains what changes when we introduce a pool.

</details>

### 86. What could go wrong if we commit a database password to GitHub?

<details>
<summary>If we delete the password in the next commit, is the problem solved?</summary>

**Someone who can read the old commit may still recover the password.** Suppose a developer pushes a password on Monday, a teammate clones the project on Tuesday, and the developer deletes the password on Wednesday. The earlier commit can still exist in both repositories.

Someone who can reach the database and authenticate with those credentials can act with the role's permissions. Our local role owns `capstone_db`, so it has more privileges than a typical API role needs.

For a one-time test, use `getpass()` as in Q85. For local application configuration, keep real values in an untracked `.env` and commit only placeholders in `.env.example`. Our repository ignores `.env`. Git ignore rules do not untrack files already committed.

If a real password was pushed, change it immediately, update the applications using it, and review possible misuse. Then address the exposed copies and repository history. Deleting the line alone leaves the old password usable.

</details>

### 87. Do 1,000 FastAPI requests require 1,000 database connections?

<details>
<summary>What happens when request 11 arrives and all ten connections are busy?</summary>

**The important number is how many requests need the database at the same time.** Opening a fresh connection for every query repeats setup and authentication. A pool lets requests borrow existing connections and return them for reuse.

Imagine one application process with a SQLAlchemy pool configured with `pool_size=10` and `max_overflow=0`. This example limits the pool to ten simultaneous connections. It can open them gradually as demand grows.

| Situation | What happens |
|---|---|
| 1,000 requests arrive one after another | One healthy connection could serve all of them in turn. |
| Ten requests hold connections | All ten are busy. |
| An eleventh request asks for a connection | It waits for a return. It can time out if the wait takes too long. |
| One request finishes its database work | The pool can lend the returned connection to a waiting request. |

Think about an endpoint that reads a product and then waits two seconds for an external service. If the database work is complete, release the connection before that wait so another request can use it.

The pool limit applies to each pool. Four worker processes with one such pool each could use up to 40 connections in total. Share the engine within a worker and give each independent request its own ORM session when needed.

</details>

Further reading includes [Psycopg basic usage](https://www.psycopg.org/psycopg3/docs/basic/usage.html), [SQLAlchemy sessions](https://docs.sqlalchemy.org/en/20/orm/session_basics.html), [connection pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html) and [GitHub guidance for exposed secrets](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

<a name="topic-88"></a>

## 🔍 Psycopg cursors and transaction states

### 88. Why did a SELECT change the connection from IDLE to INTRANS?

<details>
<summary>We only read data. Why is there a transaction?</summary>

**Psycopg 3 starts a transaction by default when you run your first query, even for a read.** A transaction groups database operations that you can finish together. Reading a product and updating its price could both belong to one transaction.

In our exercise, the query finished before we inspected the connection. Here is how to read the output.

| Output | Meaning |
|---|---|
| `IDLE` before the query | The connection is open with no transaction in progress. |
| `TUPLES_OK` on the cursor | PostgreSQL successfully produced a query result with columns. The result can contain zero or more rows. |
| `INTRANS` after the query | The connection is waiting for the next command inside an open transaction. |

The number `2` and the name `INTRANS` describe the same state. Use `conn.info.transaction_status.name` when experimenting so you can read the meaning directly.

A quick pause in the Python shell is fine. A production request that reads a table and then waits minutes for an external service can keep database locks longer than necessary. Finish the transaction once the related database work is complete.

</details>

### 89. Why did the second fetchone() return None?

<details>
<summary>Our result contained five values. How many rows was that?</summary>

**Each call to `fetchone()` reads the next row in the current result.** Our query returned one row containing five columns.

```python
("capstone_db", "capstone_user", "public", 5432, 14212)
```

The first call consumed that entire tuple. The second returned `None` because there were no unread rows. Fetching again does not rerun the SQL or finish the transaction.

Try a different query on an open connection to see the difference between a missing value and a missing row.

```python
with conn.execute("SELECT NULL::integer") as cur:
    print(cur.fetchone())  # (None,)
    print(cur.fetchone())  # None
```

`(None,)` is one row with one SQL null value. `None` on its own means there is no next row. Use the connection block in Q91 to manage the transaction around this example.

</details>

### 90. Does closing a cursor close the database session?

<details>
<summary>Can we still send another query through the same connection?</summary>

**Closing a cursor releases its resources. The direct connection and its PostgreSQL session remain open for another query.**

Imagine opening two cursors on one connection. The first reads a product and the second reads its price. Each cursor tracks its own results. Both share the connection's transaction. Closing the first cursor leaves the second usable.

In our experiment, `cursor.closed` was `True` and `conn.closed` was `False`. We could have called `conn.execute(...)` again to get another cursor. On this direct connection, `pg_backend_pid()` would still have returned the same PostgreSQL process ID. A fresh connection may have a different ID.

</details>

### 91. Does closing the cursor end the transaction? How do we finish it safely?

<details>
<summary>Watch the transaction end while the connection stays open</summary>

**Closing the cursor leaves the transaction open.** Use `conn.commit()` to finish successfully and save changes, or `conn.rollback()` to finish and discard pending changes. Both normally leave the connection available for another query.

Try this complete exercise in a local Python terminal. It only reads data and works before we create any application tables.

```python
from getpass import getpass

import psycopg

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="capstone_db",
    user="capstone_user",
    password=getpass("Database password: "),
    connect_timeout=5,
) as conn:
    print(conn.info.transaction_status.name)  # IDLE
    with conn.execute("SELECT 1") as cur:
        print(cur.fetchone())  # (1,)
    print(cur.closed, conn.closed)  # True False
    print(conn.info.transaction_status.name)  # INTRANS
    conn.rollback()
    print(conn.info.transaction_status.name)  # IDLE
    print(conn.closed)  # False

print(conn.closed)  # True
```

The inner `with` closes the cursor. We explicitly roll back to see the transaction end before we close the connection. The outer `with` closes this direct Psycopg connection. If a transaction is still open when that block ends, Psycopg commits on normal exit or rolls back if an exception escapes the block.

Compare this with manually calling `conn.close()` during a transaction. PostgreSQL discards any uncommitted changes when the session ends. Our original query only read data, so there were no edits to lose.

</details>

Further reading includes [Psycopg transaction management](https://www.psycopg.org/psycopg3/docs/basic/transactions.html) and [cursor behaviour](https://www.psycopg.org/psycopg3/docs/api/cursors.html).

<a name="topic-92"></a>

## 🔄 Commit, rollback and connection lifetime

### 92. Why is conn.autocommit False by default in Psycopg?

<details>
<summary>What if creating a product succeeds but recording its starting stock fails?</summary>

**Python's database API specifies that automatic commits start off. This lets us group several SQL statements into one transaction.** A transaction is a group of operations we want to succeed or fail together.

Imagine a future feature that creates a laptop and records ten units in stock. The business requires both records.

| Step | Separate automatic commits | One transaction |
|---|---|---|
| Insert the laptop | Already saved | Waiting for our decision |
| Insert starting stock | Fails | Fails |
| Roll back the failed work | The laptop remains because the first insert was already committed | The laptop insert is undone too |

With `autocommit=False`, Psycopg starts a transaction when we execute the first query. We decide where that group of work ends. With `autocommit=True`, we can still explicitly group statements when needed.

</details>

### 93. What is the difference between commit() and rollback()?

<details>
<summary>Can rollback undo a price change we committed yesterday?</summary>

**A successful commit saves the current transaction's changes. A rollback cancels the current transaction's pending changes.** Both end that transaction.

Suppose the saved price is 45,000 paise. In one transaction we change it to 52,000 and commit. In the next transaction we change it to 60,000 and roll back.

| Action | Price we see on this connection |
|---|---:|
| Start with the saved price | 45000 |
| Change to 52000 and commit | 52000 |
| Change to 60000 before deciding | 60000 |
| Roll back the second transaction | 52000 |

Why did we get 52000 instead of 45000? The first transaction was already finished. Restoring 45000 would require another update.

Our earlier `SELECT 100` and `SELECT 200` only read values. With no edits to save or discard, both commit and rollback appear to do the same thing when we inspect the connection state.

</details>

### 94. Does commit() close the database connection?

<details>
<summary>How can a connection be IDLE and still open?</summary>

**Committing finishes the current transaction. You can keep using the same connection.** These checks answer two different questions.

| Python expression | Expected after a successful commit | Meaning |
|---|---|---|
| `conn.info.transaction_status.name` | `'IDLE'` | There is no open transaction. |
| `conn.closed` | `False` | We can send another query. |
| `cursor.closed` | `False` | Our ordinary Psycopg cursor is still usable. |

In Q91 we saw the opposite situation. We closed the cursor and the transaction stayed open. A cursor, a transaction and a connection each have their own lifetime.

</details>

### 95. Can one connection execute multiple transactions during its lifetime?

<details>
<summary>How many times did we connect in this example?</summary>

**One direct connection can handle many transactions in sequence.** Read each row as the next action on the same connection with default Psycopg settings.

| Action | Transaction state afterward | Connection |
|---|---|---|
| Connect | IDLE | Open |
| Execute `SELECT 100` | INTRANS, first transaction | Open |
| Commit | IDLE | Open |
| Execute `SELECT 200` | INTRANS, second transaction | Open |
| Roll back | IDLE | Open |
| Close connection | Session ended | Closed |

We connected once and completed two transactions. If we had opened two cursors at the same time on this connection, they would have shared its current transaction.

</details>

### 96. Why does the next SELECT change IDLE back to INTRANS?

<details>
<summary>Did commit switch on automatic commits?</summary>

**Calling `commit()` finishes one transaction. It leaves the `autocommit` setting unchanged.** With automatic commits off, Psycopg begins a fresh transaction when the next query needs one.

Try this with an open, idle connection called `conn` in the Python shell.

```python
print(conn.autocommit)  # False
print(conn.info.transaction_status.name)  # IDLE
with conn.execute("SELECT 200") as cur:
    print(cur.fetchone())  # (200,)

print(conn.info.transaction_status.name)  # INTRANS
conn.rollback()
print(conn.info.transaction_status.name)  # IDLE
```

The transaction starts when the query runs. Reading the row and closing the cursor leave that transaction open. The rollback finishes it.

</details>

### 97. Why should pg_backend_pid() return the same value across a commit?

<details>
<summary>Does a new transaction require a new PostgreSQL process?</summary>

**The PID identifies the PostgreSQL process serving our direct connection.** A commit ends a transaction while the server continues handling the same session.

Try this read-only example in a Python terminal. The expected result is two equal numbers followed by `True`. Your actual numbers depend on the connection.

```python
from getpass import getpass

import psycopg

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="capstone_db",
    user="capstone_user",
    password=getpass("Database password: "),
    connect_timeout=5,
) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT pg_backend_pid()")
        first_pid = cur.fetchone()[0]
        conn.commit()
        cur.execute("SELECT pg_backend_pid()")
        second_pid = cur.fetchone()[0]
        conn.rollback()
        print(first_pid, second_pid, first_pid == second_pid)
```

`fetchone()` returns a one-column tuple such as `(14212,)`. The `[0]` extracts the number. Compare the two readings during this run. An earlier connection that you already closed may have had a different PID.

The same PID is expected here because Python connects directly to PostgreSQL. A proxy that assigns different server connections between transactions can change this behaviour.

</details>

Further reading includes [Python's database API](https://peps.python.org/pep-0249/), [Psycopg transaction management](https://www.psycopg.org/psycopg3/docs/basic/transactions.html) and [PostgreSQL session information](https://www.postgresql.org/docs/17/functions-info.html).

<a name="topic-98"></a>

## 🧪 Testing the health endpoint and understanding pytest collection

### 98. Why is checking only the HTTP status code insufficient?

<details>
<summary>What if the server sends HTTP 200 but says it is unhealthy?</summary>

**The HTTP status tells us how the server reported the request outcome. The body tells us what the application actually returned.** Our [health test](tests/api/test_health.py) checks both.

| Response from /health | Checking HTTP 200 alone | Also checking the status field equals `ok` |
|---|---|---|
| HTTP 200 with `{"status": "ok"}` | Pass | Pass |
| HTTP 200 with `{"status": "unhealthy"}` | Pass | Fail |
| HTTP 200 with `{"message": "ok"}` | Pass | Fail because `status` is missing |

We tried the second case in a temporary copy of the project. The HTTP assertion passed and the new body assertion caught the incorrect value.

What if the response also includes a `version` field? Checking only `status` allows that addition. Comparing the entire dictionary catches any extra field. Choose the check that matches what the API promises.

</details>

### 99. Why does the health test require database settings even though it never queries PostgreSQL?

<details>
<summary>What happens before the test sends its first request?</summary>

**The test imports the whole FastAPI application. Python runs the top-level statements in each module it loads for the first time.** Follow the imports in our project.

1. [test_health.py](tests/api/test_health.py) imports the application from [main.py](app/main.py).
2. The application imports the [products router](app/routers/products.py) to register its routes.
3. The router imports `get_db` from [session.py](app/db/session.py).
4. While loading that file, Python runs `Settings()`. Pydantic immediately checks the database host, port, name, user and password.

Python can load a function definition without calling the function. In this case, `get_db` never needs to run for the health request. The settings check already happened outside that function.

| Experiment | Observation |
|---|---|
| No database settings and no local `.env` | Five missing-field errors during test collection |
| Valid dummy settings with an unreachable database host | The health test passes |

The SQLAlchemy engine can be created before a physical connection is needed. Our health handler never asks for a connection, so this endpoint can respond even when PostgreSQL is unavailable. It tells us the application can respond. Testing database availability would require a separate check.

</details>

### 100. Can a pytest fixture supply missing settings before a test module is imported?

<details>
<summary>Why can an automatic fixture still be too late?</summary>

**A fixture can prepare values before a test runs, but pytest must first import the test module to discover that test.** This discovery phase is called collection.

| Phase | What happens in our health test |
|---|---|
| Collection | Python imports the test file and executes its top-level imports. This is where missing settings currently stop us. |
| Setup | pytest runs the requested fixtures and prepares the client. |
| Test | The client requests `/health` and the assertions run. |
| Teardown | The fixture resumes after `yield` and closes the test client. |

Writing a fixture above the test in the file registers it. Its body runs later. Even `autouse=True` cannot fix a failure that occurs while importing the module during collection.

One solution is to give the client fixture a settings fixture as a dependency. The settings fixture supplies test-only environment values. Then the client fixture imports the application inside its body and creates the client. Check for other top-level imports that could still load the app earlier.

A useful verification is to run the tests in a fresh process without a developer's `.env`. Test-only values should be sufficient for the health test, and the suite should leave the developer's real credentials untouched.

</details>

<a name="topic-101"></a>

## 🧪 Testing the products endpoint without PostgreSQL

### 101. Which layer asks PostgreSQL for the products?

<details>
<summary>At what point does the application actually need a database connection?</summary>

**The repository asks SQLAlchemy to execute the query.** Follow one request to `GET /api/v1/products/`.

1. FastAPI calls `get_db` to supply a session to the [router](app/routers/products.py).
2. The router passes the session to the [service](app/services/products.py).
3. The service asks the [repository](app/repositories/product_repository.py) for all products.
4. The repository builds a statement that orders products by ID. At this point, Python has only described the query.
5. When the repository calls `session.scalars(statement)`, SQLAlchemy obtains a connection if needed and uses Psycopg to communicate with PostgreSQL.

This explains why a health request can succeed with an unreachable database. The health handler never reaches step 5.

</details>

### 102. Which component should we replace to test the router and service together?

<details>
<summary>Would the test catch a service that accidentally returns only the first product?</summary>

**Replace the repository function and keep the router and service running.** Imagine the test supplies two product objects, Laptop and Keyboard. We expect the HTTP response to contain both.

| What we replace | What happens if the real service drops Keyboard? |
|---|---|
| Service | The test can still pass because the replacement supplies the finished answer. |
| Repository | The real service receives two objects. An assertion checking both products catches the missing Keyboard. |

Our service imports the repository module. In the [listing tests](tests/api/test_products.py), `products` refers to the service module. Use pytest's `monkeypatch.setattr` to replace `get_all_products` on `products.product_repository` before making the request. The replacement should accept the same `session` keyword and return a list of ORM objects. The service still has to turn them into `ProductResponse` objects.

FastAPI's `dependency_overrides` works on dependencies such as `get_db`. Our service calls the repository as a regular Python function. Overriding `get_db` with a simulated session is another way to avoid PostgreSQL if we want the real repository code to run too.

</details>

### 103. Can dummy database settings alone prevent a query?

<details>
<summary>What if the test database happens to exist on your machine?</summary>

**Environment variables choose where the application tries to connect.** With the original repository in place, the products endpoint still tries to execute the query.

Suppose the fixture sets the database name to `test_db` on `localhost`. On one laptop, the request fails because PostgreSQL is stopped. On another, those credentials work and the test reads whatever rows happen to exist. Neither outcome gives us control over the test data.

To test the empty response, have the replacement repository return an empty list. The real service and router should then produce HTTP 200 with `[]`. We can test this even if our development database contains three products, without deleting any of them.

</details>

<a name="topic-104"></a>

## 🧪 Product fixtures and monkeypatching

### 104. Why does sample_products return ORM objects?

<details>
<summary>What does the service receive before it converts a Laptop into JSON?</summary>

**The fixture should match the repository’s output.**

The [repository](app/repositories/product_repository.py) returns a list of `Product` objects. Our [fixture](tests/conftest.py) builds Laptop and Keyboard in that form. The service still has to read their attributes and build `ProductResponse` objects. Providing finished responses could hide a broken conversion.

</details>

### 105. Does constructing a Product insert a row?

<details>
<summary>Could a fake Laptop with ID 1 overwrite your real Laptop?</summary>

**Constructing a Product creates a Python object in memory.**

Defining the model registers the table description. Creating an instance gives us one object. In the usual ORM workflow, adding a new instance to a session makes it pending, flushing sends the insert, and committing makes the transaction permanent. Our fixture never adds its objects to a session.

</details>

### 106. Why does this fixture return a fresh list?

<details>
<summary>What if one test removes Keyboard from the list?</summary>

**Building the list and both products inside the fixture gives the next test fresh data.**

The default function scope runs the fixture separately for each test that requests it. Returning the same global list each time would still share changes. A simple `return` is enough here because the fixture has nothing to close. The client fixture uses `yield` so it can exit the client context after the test.

</details>

### 107. Does naming a function fake_get_all_products replace the original?

<details>
<summary>What if you define the fake and immediately make the request?</summary>

**The name is a convention. The test must install the replacement before making the request.**

In [the listing tests](tests/api/test_products.py), `monkeypatch.setattr` changes the function the service will find. Making the request first would let the original function run. Pytest restores the patched attribute during cleanup, even after a failed assertion.

</details>

### 108. Why define the fake inside the test?

<details>
<summary>How does it know which two products to return?</summary>

**A nested function can read names from its enclosing test.**

Pytest gives the test its `sample_products` list. The fake can use that list later when the service calls it. This is a closure. The empty-catalogue test can define its own fake that returns an empty list without requesting the product fixture.

</details>

### 109. Who supplies the session to the fake?

<details>
<summary>Why would renaming its only parameter to db_session break the test?</summary>

**The service supplies the session using the keyword `session`.**

Python matches keyword arguments by name. A fake accepting only `db_session` would reject the keyword `session` before its body runs. With a positional call the name could differ. The fake accepts the session and never queries it, so this request can succeed with PostgreSQL stopped.

</details>

### 110. Why pass the fake function without parentheses?

<details>
<summary>What would happen if the replacement were a list?</summary>

**Passing the function lets the service call it later.**

Calling the fake during setup without a session would immediately raise `TypeError`. Calling it with a session would produce a list. If we patched in that list, the service would try to call a list and fail. The service needs a callable that returns the list.

</details>

### 111. Why did a change to the import break both listing tests?

<details>
<summary>Why did pytest say the service had no attribute named get_all_products?</summary>

**Patch the attribute that the running code actually reads.**

Previously the service imported the function directly. It had its own name `get_all_products`. Now it imports `product_repository` and looks up the function on that module. The tests therefore patch `get_all_products` on `products.product_repository`. Importing the same repository module directly in the test also works because both references point to the same module object.

</details>

### 112. What can the listing tests prove about the SQL query?

<details>
<summary>Would removing ORDER BY make the fake return Keyboard first?</summary>

**The fake supplies its own order, so these tests cannot verify the SQL.**

The router and service run, but the real query never does. A separate integration test can insert known rows in a test database and call the actual repository. A test using the real database could survive the import refactor unchanged because it never patches that name.

</details>

<a name="topic-113"></a>

## 📦 Checking complete and empty responses

### 113. Why is a count of two products insufficient?

<details>
<summary>What if Laptop and Keyboard exchange prices?</summary>

**The number of rows can be correct while individual values are wrong.**

Our Laptop costs `4500000` paise and Keyboard costs `150000`. Swapping them leaves two valid positive integers and two products. Comparing the complete response catches the mistake.

</details>

### 114. Why write the expected response independently?

<details>
<summary>What if someone removes price_minor from ProductResponse?</summary>

**An independent expectation can catch a mistake shared by the schema and service.**

If the test builds its expected JSON using the same schema, both sides might silently lose the price. An expected dictionary that explicitly includes `price_minor` makes that change visible.

</details>

### 115. Which assertions does a complete JSON comparison cover?

<details>
<summary>Do we also need to count products and fields?</summary>

**Equality with the expected list checks its length, product order, dictionary keys and values.**

An extra field or a missing product fails the comparison. Reordering the keys inside a dictionary is fine. Keep the HTTP status check separate. If an exact numeric type matters, check it explicitly because Python considers `1` and `1.0` equal.

</details>

### 116. Why return 200 with an empty array?

<details>
<summary>What should a brand-new shop display?</summary>

**The catalogue exists and the request succeeded with zero products.**

Our endpoint promises a list, so a new shop returns `[]`. A client can count the results and show an empty catalogue. A 204 response has no body, so a client expecting JSON would need a separate path.

</details>

### 117. How does an empty array differ from null?

<details>
<summary>Can a client loop over either result?</summary>

**An empty array is a collection with zero items. JSON null means no value.**

In Python, decoding `[]` gives a list and a loop runs zero times. Decoding `null` gives `None`, and trying to iterate over it raises `TypeError`. Our list response schema accepts an empty list.

</details>

### 118. Why should a missing product ID produce a different response?

<details>
<summary>What if product 999 is absent in an otherwise busy shop?</summary>

**A request for one specific product asks whether that individual resource exists.**

A list query can succeed with no matches. For the planned single-product endpoint, a successful lookup that finds no product 999 should lead to HTTP 404. An unreachable database cannot tell us whether that product exists.

</details>

### 119. Why test the empty catalogue separately?

<details>
<summary>What if someone logs the first product’s SKU before returning the list?</summary>

**Zero products exercises a path where the conversion loop never runs.**

Reading the first item works for Laptop and Keyboard but raises `IndexError` for an empty list. Another bug might supply a default product and still return 200. The empty test checks both the status and `[]` so it catches both kinds of failure.

</details>

<a name="topic-120"></a>

## 🔍 Primary keys and the SQLAlchemy identity map

### 120. What does Session.get need for a product lookup?

<details>
<summary>Why did passing id or Product.id fail?</summary>

**Supply the mapped class and the requested primary key value.**

For Laptop, the class is `Product` and the value is `1`. SQLAlchemy already knows which column is the primary key. `Product.id` describes a column, while bare `id` normally refers to Python’s built-in function. Neither identifies the mapped class as required.

</details>

### 121. Can Session.get find a product by its unique SKU?

<details>
<summary>Does a unique index make LAP-001 a primary key?</summary>

**Session.get uses the mapped primary key.**

Our primary key is the integer ID. A unique rule prevents duplicate SKUs, but searching for `LAP-001` still needs a query that explicitly filters by SKU.

</details>

### 122. Why does the repository return Product or None?

<details>
<summary>How did the local lookup for ID 999 finish?</summary>

**The repository reports the lookup result and leaves application policy to its caller.**

ID 1 produced a `Product`. ID 999 produced `None`. The annotation `Product | None` describes both outcomes. Returning the lookup result directly covers both. A database connection failure raises an exception.

</details>

### 123. Why did two lookups leave one identity-map entry?

<details>
<summary>What does the key (Product, (1,), None) mean?</summary>

**A session tracks a loaded object by its database identity.**

The key includes the mapped class, primary key values and an optional identity token. The tuple can hold multiple columns for a composite key. Here both lookups refer to Product 1, so while the first object remains loaded, the second lookup can reuse it.

</details>

### 124. How do is and == differ for two products?

<details>
<summary>Does the same database ID guarantee the same Python object?</summary>

**`is` checks whether two names refer to one object. `==` uses the type’s equality rules.**

Our model uses default identity-based equality. In the experiment, both comparisons were true in one session. Across two independent sessions both were false, even though both `.id` values were 1. A class with custom equality rules could give a different result for `==`.

</details>

### 125. Why do independent sessions load separate objects?

<details>
<summary>Can the next API request rely on the previous request’s Laptop?</summary>

**Each session maintains its own identity map.**

Two sessions can each contain an entry for Product 1 and point to different Python objects. The integer returned by Python’s `id()` identifies a live object. The product’s `.id` identifies a database row. The numbers serve different purposes.

</details>

### 126. Why did three lookups issue two SELECT queries?

<details>
<summary>Predict the queries for IDs 1, 1 and 2 in a fresh session.</summary>

**The second lookup reused the first live, unexpired object.**

The first ID 1 lookup loaded Laptop. The second ID 1 lookup reused it. ID 2 required a query for Keyboard. A fully expired object can require a refresh. An ordinary executed SELECT still queries the database and may then reuse an existing Python object for a matching row.

</details>

### 127. What does cached since 1082s ago mean in the SQL log?

<details>
<summary>Why did a cached statement still appear beside SELECT?</summary>

**The engine reused compiled SQL. PostgreSQL still looked up the row.**

The engine can reuse the same statement structure with parameter 1 or 2. The time describes how long the compiled statement has been cached. In our experiment the second Laptop lookup produced no SELECT at all. That was the session identity map at work.

</details>

<a name="topic-128"></a>

## 🧩 Service design and missing products

### 128. Why raise ProductNotFoundError in the service?

<details>
<summary>Could returning None from a service also be reasonable?</summary>

**Use an exception when this operation requires a product to exist.**

An optional search could legitimately return `None`. Our single-product service promises a product on success. It turns a missing result into one named error that callers can recognize. This keeps the decision in one place.

</details>

### 129. Why keep HTTPException out of this service?

<details>
<summary>How might three callers handle the same missing product?</summary>

**Each caller can translate the application error into its own response.**

A FastAPI handler can send a 404. A background job can skip the missing item and continue. A command-line tool can display a message. None of these choices needs to be built into the service.

</details>

### 130. What if the router forgets to handle None?

<details>
<summary>Will FastAPI automatically choose 404?</summary>

**FastAPI needs an explicit mapping for a missing product.**

If a route promises `ProductResponse` and returns `None`, response validation fails and normally produces a server error. If the response allows `None`, the endpoint could send 200 with `null`. An unhandled custom exception also needs an API handler to produce the intended 404.

</details>

### 131. Why use a custom exception instead of ValueError?

<details>
<summary>What if two unrelated failures both use ValueError?</summary>

**A named exception lets callers recognize one specific condition.**

A missing product and a duplicate SKU require different responses. Catching `ProductNotFoundError` lets the handler identify a missing product without searching for words in an error message.

</details>

### 132. How can identical service and repository function names cause recursion?

<details>
<summary>Which function does Python find after the service defines get_product_by_id?</summary>

**A later definition can replace a directly imported name in the service module.**

An unqualified call may then call the service itself repeatedly until Python raises `RecursionError`. Our [service](app/services/products.py) calls through `product_repository`, which makes the intended function clear. An import alias also works.

</details>

### 133. Why check product is None explicitly?

<details>
<summary>Could a value be false in a condition and still be present?</summary>

**The repository uses `None` as the specific signal for a missing row.**

An empty list, zero and an object with custom truth rules can all be false in a condition. An explicit check communicates the exact case we handle. This also explains why an empty catalogue is still a valid result.

</details>

### 134. Why does the service promise ProductResponse without None?

<details>
<summary>What does a caller receive for ID 1 and ID 999?</summary>

**The annotation describes normal return values.**

The service converts Laptop to `ProductResponse` by reading the ORM attributes. For a missing ID it raises `ProductNotFoundError` and returns no value to the caller. A handler further up can deal with the exception.

</details>

### 135. Why did Python raise AttributeError before ProductNotFoundError?

<details>
<summary>What happens while evaluating product.id when product is None?</summary>

**Python evaluates an exception constructor’s arguments before calling it.**

The old branch tried to read `.id` from `None`. That failed before Python could construct our exception. The requested ID 999 was already available as `product_id`, so the corrected service uses that input.

</details>

### 136. Could a type checker have caught the earlier service bugs?

<details>
<summary>Why did the listing tests pass while the lookup was broken?</summary>

**With the annotations available, a static checker can flag a missing argument and an invalid attribute access.**

The repository requires both a session and an ID. Inside the missing-product branch the checker can also infer that `product` is `None`. This is called type narrowing. Our listing tests never called the new lookup. Static analysis and runtime tests answer different questions.

</details>

### 137. Should a connection failure become ProductNotFoundError?

<details>
<summary>What can we conclude if PostgreSQL is offline?</summary>

**A failed query leaves the product’s existence unknown.**

Only a completed lookup that finds no row justifies the missing-product error here. Let database failures reach the appropriate error handler. Reporting a 404 during an outage could convince a client that an existing Laptop was deleted.

</details>

<a name="topic-138"></a>

## 🐍 Reading and handling Python exceptions

### 138. Why inherit from Exception?

<details>
<summary>Should a handler for ordinary application failures catch Ctrl+C?</summary>

**`Exception` is the usual base for application errors.**

`BaseException` is the root of the hierarchy. `KeyboardInterrupt` and `SystemExit` sit outside the ordinary `Exception` branch so a general application handler can let interruptions and exits pass through.

</details>

### 139. Why pass the message to the parent constructor?

<details>
<summary>How does Python know what to display for a missing product?</summary>

**The parent constructor records the arguments used by the standard exception display.**

Our [exception class](app/exceptions/products.py) passes one message to its parent. For ID 999, `str(exc)` displayed `Product with ID 999 not found`. Storing a separate `.message` is optional here. It is an attribute our class defines.

</details>

### 140. Why store product_id when the message already includes it?

<details>
<summary>What if we change the message to Product 999 is unavailable?</summary>

**Code can read the integer directly even when the wording changes.**

The test can check that `exc.product_id` equals 999. A log can record that number separately. Neither needs to extract digits from a sentence. In our run, `vars(exc)` showed the two attributes we assigned, `product_id` and `message`.

</details>

### 141. How do raise and return change the flow?

<details>
<summary>Should the service catch the error it just raised?</summary>

**A return gives the caller a result. Raising transfers control to a matching handler.**

The handler might be in the same function or several calls above it. Our service has no recovery step for a missing product, so it lets the caller handle it. Catching the error just to return `None` would undo our service decision.

</details>

### 142. How do str(exc) and repr(exc) differ?

<details>
<summary>Which output showed the exception class in the ID 999 experiment?</summary>

**`str` gives readable text. `repr` gives a representation useful for debugging.**

| Expression | Observed output |
|---|---|
| `str(exc)` | `Product with ID 999 not found` |
| `repr(exc)` | `ProductNotFoundError('Product with ID 999 not found')` |

The representation shows the stored message. Our constructor actually expects an integer ID, so copying that representation is not a reliable way to recreate the exception. An API should only expose messages intended for its clients.

</details>

### 143. Why does exc.args contain a tuple with one item?

<details>
<summary>Why is there a comma after the message?</summary>

**Exceptions can carry several positional arguments, and Python keeps them in a tuple.**

Our constructor accepts the integer 999 and passes a single formatted message to its parent. The experiment printed `('Product with ID 999 not found',)`. The trailing comma marks a one-item tuple. The original integer remains available through `exc.product_id`.

</details>

### 144. Why catch ProductNotFoundError specifically?

<details>
<summary>Would a broken database connection count as passing the missing-product test?</summary>

**Only the expected exception proves that the service recognized a missing product.**

A broad handler that treats every exception as success could accept a database failure or the earlier `AttributeError`. Catching only `ProductNotFoundError` leaves those failures visible. Checking the ID also catches an error raised for the wrong product.

</details>

### 145. Why would the else block deliberately fail a test?

<details>
<summary>What if the service quietly returns None for product 999?</summary>

**The `else` block runs when the `try` block reaches its end normally.**

In our missing-product experiment, normal completion means the expected exception never arrived. That is why the `else` block raises `AssertionError`. If the right exception occurs, its handler checks the details and `else` is skipped. If an unrelated exception occurs, it propagates.

| Local service check | Observed result |
|---|---|
| Existing ID 1 | A `ProductResponse` for Laptop with SKU `LAP-001` and price `4500000` paise |
| Missing ID 999 | `ProductNotFoundError` |
| Inspect the caught exception | ID 999, the expected message and a one-item argument tuple |

These checks call the service directly. An HTTP test still needs to verify how the API translates the exception.

</details>

<a name="topic-146"></a>

## 🛣️ Product paths, validation and missing IDs

### 146. Why put product_id in the path?

<details>
<summary>What is the difference between opening Laptop and searching the catalogue?</summary>

**The path identifies the individual product we want to open.** In our [router](app/routers/products.py), `GET /api/v1/products/1` asks for the one product with ID 1. The response is a single product.

A future search such as `GET /api/v1/products/?name=Laptop` would filter a collection. It could match zero, one or several products and still return a list. This is a design choice that helps a client predict the response shape.

</details>

### 147. Why does an integer ID also need a positive-value rule?

<details>
<summary>Which of abc, -1, 0 and 1 can be parsed as integers?</summary>

**An integer can be negative, zero or positive. Our API accepts only positive IDs.** The route needs both an integer annotation and a greater-than-zero rule. FastAPI lets us express this with `Annotated` and `Path` using `gt=0`.

The draft left the parameter untyped. That meant even the URL segment `1` reached the service as text. The service’s own type hint does not convert a value during an ordinary Python call. The route’s `response_model` describes outgoing data.

| URL segment | Integer check | Positive-value check | Call the product service? |
|---|---|---|---|
| `abc` | Fails | Unnecessary | No |
| `-1` | Passes | Fails | No |
| `0` | Passes | Fails | No |
| `1` | Passes | Passes | Yes |

</details>

### 148. Should an invalid ID such as -1 return 400, 404 or 422?

<details>
<summary>How can we reject -1 before checking the products table?</summary>

**FastAPI’s default request validation handler returns 422 when a declared path constraint fails.** With a positive integer rule in place, FastAPI rejects `-1` before the endpoint calls the service. Pydantic helps identify the validation error. FastAPI decides how to report it over HTTP.

400 is a broader client error that an application could choose through a custom handler. For this project we keep the default. A value like 999 passes validation, so we need the lookup to learn whether it exists. If the lookup succeeds and finds no row, the intended response is 404.

</details>

### 149. Does FastAPI automatically turn ProductNotFoundError into a 404?

<details>
<summary>What will Swagger UI and a test see before we register a handler?</summary>

**FastAPI needs an explicit rule connecting our custom exception to HTTP 404.** The [service](app/services/products.py) knows the requested product is missing. The [exception](app/exceptions/products.py) carries the ID and a message. Its class name alone gives FastAPI no HTTP status.

For a missing product 999, an unhandled exception normally produces HTTP 500 in Swagger UI. The default test client re-raises the exception in the test, so pytest can show a traceback instead of returning a response object. Both observations can come from the same failure.

A handler registered on the application can translate this specific exception into a 404 response. A database outage should stay separate because we could not determine whether the product exists.

</details>

<a name="topic-150"></a>

## 🧭 Centralized exception handling in FastAPI

### 150. How does FastAPI choose the handler for a missing product?

<details>
<summary>How did the same request for product 999 change from 500 to 404?</summary>

**The decorator registers a handler for an exception class.** In [main.py](app/main.py) we registered a function for `ProductNotFoundError`. The [service](app/services/products.py) raises that exception when the repository finds no row. As it travels back through the router, FastAPI’s exception handling machinery finds the registered handler and calls it.

The handler chooses HTTP 404 and supplies the message. Renaming the function to `product_not_found_handler` would leave the mapping intact. The decorator identifies the exception class, and the function name is for the reader.

</details>

### 151. Why accept a Request if the handler only uses the exception?

<details>
<summary>What could the request tell us that product_id alone cannot?</summary>

**FastAPI passes both the current request and the exception when calling an HTTP exception handler.** Keep both parameters even if the handler only needs one today.

Imagine a future delete endpoint. Both a lookup and a deletion could raise the same error for ID 999. The exception tells us which product was missing. The request tells us whether the caller used GET or DELETE and which path they called. That context is useful in a log while the client can receive the same short message.

</details>

### 152. Why return JSONResponse when a regular endpoint can return a dictionary?

<details>
<summary>Why can the health endpoint return a dictionary directly?</summary>

**FastAPI converts ordinary endpoint results into HTTP responses. An exception handler supplies the response itself.** When the service raises, the endpoint never reaches its normal return. The handler must return a response object.

For product 999, `JSONResponse` combines three pieces the client needs.

| Part | Example |
|---|---|
| Status | 404 |
| Content type | `application/json` |
| Body | `{"detail": "Product with ID 999 not found"}` |

The dictionary supplies the body data. The response object takes care of encoding it and sending it with the chosen status and headers. Other response types are available if the API needs a different format.

</details>

### 153. Why centralize this rule instead of repeating try-except blocks?

<details>
<summary>What if the team decides to include a product ID field in every missing-product response?</summary>

**One handler gives each route the same rule for translating the exception into HTTP.** A future update or delete operation could raise the same error. Changing the shared handler would update all three responses together. With separate handlers in each route, one might still send an older error format.

A local handler is useful when the caller has a different recovery action. For example, a background import might skip the missing item and continue processing the next row.

</details>

### 154. What goes wrong if a catch-all handler reports every unexpected error as 404?

<details>
<summary>Would a PostgreSQL outage prove that product 999 is missing?</summary>

**A failed lookup can leave us unsure whether the product exists.** If a connection fails, telling a client that a product was deleted could lead them to remove a valid item from their catalogue.

| What happened? | Appropriate outcome in our API |
|---|---|
| The ID is zero or negative | FastAPI rejects the request with 422 |
| The lookup succeeds and finds no matching row | Our specific handler returns 404 |
| A programming error prevents the lookup | Report a server error, normally 500 |

To test the missing case, have the fake repository return `None` for 999. Let the real service raise the exception. Check the HTTP status and the full message. A generic 404 for a misspelled URL should fail that test.

</details>

<a name="topic-155"></a>

## 🧪 Testing a missing product by ID

### 155. What should the fake repository return for a missing product?

<details>
<summary>What did the real repository return for ID 999 in our Python shell?</summary>

**Return `None` to simulate a successful lookup that found no row.** The [API test](tests/api/test_products.py) replaces only the repository lookup. The real service then decides what a missing result means, and the real HTTP handler chooses the response.

</details>

### 156. What would we miss if the fake raised ProductNotFoundError itself?

<details>
<summary>Imagine someone removes the missing-product check from the service.</summary>

**The test could pass even after the service lost its missing-product check.** If the fake raises immediately, execution jumps to the handler before the service examines the result. Returning `None` makes the service responsible for recognizing the missing product and attaching the requested ID to the error.

</details>

### 157. Why check the full response body as well as 404?

<details>
<summary>What if we accidentally request /api/v1/producs/999?</summary>

**An unknown URL can also produce a 404.** A typo can give a generic “Not Found” response without reaching the service. Checking that the body equals `{"detail": "Product with ID 999 not found"}` catches the typo and verifies which product the message identifies.

</details>

### 158. What happens to the test if the exception handler is removed?

<details>
<summary>Why could Swagger show 500 while pytest reports ProductNotFoundError?</summary>

**The default TestClient re-raises an unhandled application exception in the test.** The request can fail before the test receives a response to inspect. A client talking to the running server normally receives HTTP 500. Keeping the default test behaviour makes the original failure visible in the traceback.

</details>

### 159. Does seeing 999 in the message prove the repository received 999?

<details>
<summary>What if the service always asks the repository for ID 1?</summary>

**The message proves which ID the service used for the exception. The repository call is a separate step.** Imagine the service receives 999, queries 1 by mistake, then builds an error using the original 999. A fake that always returns `None` hides that mistake.

One option is to check the received ID inside the fake. Another is to use the same sample lookup for both tests. If the service accidentally asks for 1, the fake finds Laptop and the expected 404 fails. A successful request for 2 should also return Keyboard, which catches a lookup hardcoded to 1.

</details>

<a name="topic-160"></a>

## 🧪 Sharing a product lookup fixture

### 160. Can a pytest fixture depend on other fixtures?

<details>
<summary>How does the fake lookup get Laptop and Keyboard if the test only requests client and mock_get_product_by_id?</summary>

**Pytest prepares each fixture’s dependencies before running that fixture.** In [conftest.py](tests/conftest.py), `client` asks for `test_env` so the settings are ready before it imports the app. Similarly, `mock_get_product_by_id` asks for `sample_products` and `monkeypatch`. Pytest supplies the products and the patching tool before the fixture installs the fake.

</details>

### 161. Does every fixture need an explicit return value?

<details>
<summary>What value does the test receive for mock_get_product_by_id?</summary>

**A fixture can finish without an explicit return. Python then supplies `None`.** The [product tests](tests/api/test_products.py) request the fixture so that pytest runs its setup. They never need to read its return value.

There are two functions here. The outer fixture installs the replacement before the test. The inner fake returns a product or `None` later, when the service calls it.

</details>

### 162. How can a fixture help without returning or yielding anything?

<details>
<summary>Why can two tests use the same fixture yet receive different HTTP responses?</summary>

**The fixture changes which function the service calls.** Its work is complete once the fake is installed. Each test then chooses its own URL.

| Requested ID | Fake repository result | Expected HTTP result |
|---|---|---|
| 1 | Laptop | 200 with Laptop |
| 2 | Keyboard | 200 with Keyboard |
| 999 | No match, so `None` | 404 with the missing ID |

This makes the fake sensitive to the ID. If the service mistakenly passes 1 for a request for 999, the fake returns Laptop and the 404 test fails.

</details>

### 163. Who restores the repository function after the test?

<details>
<summary>What if an assertion fails before the test reaches its last line?</summary>

**Pytest’s `monkeypatch` fixture records the original attribute and restores it during teardown.** That cleanup runs even when an assertion fails. Our fixture can finish before the request starts because the patch stays active through the test. There is no need to add a manual undo step.

</details>

### 164. What does the second argument to next do?

<details>
<summary>What would happen to the 404 test if we removed the fallback?</summary>

**The second argument supplies a default when the search produces no match.** For ID 2 the search skips Laptop, finds Keyboard and stops. For ID 999 it runs out of products and returns the default, `None`. That matches the real repository’s missing-row behaviour.

Without the default, `next()` raises `StopIteration`. The service never receives `None`, so it never raises `ProductNotFoundError` and the intended 404 handler does not run.

</details>

<a name="topic-165"></a>

## 🧪 Testing invalid product IDs

### 165. Why validate the path before calling the endpoint?

<details>
<summary>What would the service receive if a client requested /api/v1/products/abc?</summary>

**FastAPI checks whether the URL value satisfies the rules declared on the [route](app/routers/products.py).** The endpoint expects a positive integer. FastAPI can convert the text `2` to an integer and pass it along. It cannot convert `abc`, so it reports a validation error and skips the endpoint function.

</details>

### 166. Should an invalid ID trigger a product lookup?

<details>
<summary>Why do 0 and 999 take different paths?</summary>

**We can reject 0 using the path rule alone.** The value 999 passes the rule, so we need a lookup to learn whether it exists. A missing row then leads to 404. A dependency such as `get_db` may still run during request preparation. Creating a session and querying for a product are separate operations.

</details>

### 167. How can we prove the repository function was never called?

<details>
<summary>Would a 422 response reveal an unnecessary lookup?</summary>

**Replace the lookup with a test double that records calls, then verify it received none.** In the [parameterized test](tests/api/test_products.py), use pytest’s monkeypatch to install a fresh `unittest.mock.Mock` in place of `products.product_repository.get_product_by_id` before the request. After each request, use the mock’s `assert_not_called()` alongside the HTTP checks.

A 422 tells us what the client received. A call check tells us whether that specific function ran. A function can run and return `None`, so inspecting the return value cannot establish that it was skipped. This check covers the named lookup only.

</details>

### 168. Why do three different inputs produce 422 but different error types?

<details>
<summary>Which values can be converted to integers?</summary>

**The HTTP status groups validation failures together. The error type identifies the failed rule.**

| Input | What failed? | Expected error type |
|---|---|---|
| `-1` | It is below the allowed range. | `greater_than` |
| `0` | The lower boundary is excluded. | `greater_than` |
| `abc` | The text cannot be parsed as an integer. | `int_parsing` |

All three errors should point to `["path", "product_id"]`. If checking both location and type, look for them on the same error entry. There is no need to depend on the exact English message.

</details>

### 169. Why test the endpoint if we already test Pydantic schemas?

<details>
<summary>What happens if someone changes the path rule to allow zero?</summary>

**Schema tests check model fields. API tests also check how the route handles an actual request.** Imagine changing the path rule from greater than zero to greater than or equal to zero. Neither `ProductCreate` nor `ProductResponse` changed, so their tests can stay green. The request for `/api/v1/products/0` would reach the service and the API test would catch the regression.

</details>
