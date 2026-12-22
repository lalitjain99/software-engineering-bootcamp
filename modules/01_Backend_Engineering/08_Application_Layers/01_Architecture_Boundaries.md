# Topic 08 — Part 1: Architecture Boundaries

> **Single learning goal:** Separate HTTP handling, business decisions, and data storage so that each part of the application has one clear responsibility.

## 🧩 Start With the Problem

A small FastAPI endpoint often begins like this:

~~~python
products: list[dict] = []


@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    for existing_product in products:
        if existing_product["sku"] == product.sku:
            raise HTTPException(
                status_code=409,
                detail="SKU already exists",
            )

    new_product = {
        "id": len(products) + 1,
        "name": product.name,
        "sku": product.sku,
        "price": product.price,
    }

    products.append(new_product)
    return new_product
~~~

This is not automatically bad code. For a small learning example, keeping everything together makes the complete request easy to see.

The endpoint currently does three different jobs:

1. It handles HTTP.
2. It applies a business rule.
3. It stores and retrieves data.

As the application grows, each job becomes more complicated.

## 📈 How the Endpoint Grows

Imagine that product creation now requires:

- Validating the HTTP request body
- Rejecting a duplicate SKU
- Applying a category-specific pricing rule
- Checking whether the supplier is active
- Saving the product in a database
- Recording an audit event
- Notifying another component
- Returning the correct HTTP status and response shape

If all of this remains inside one route function, the function becomes difficult to read, test, and change:

~~~python
@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    # HTTP input handling
    # duplicate-SKU query
    # supplier query
    # pricing rules
    # database insert
    # transaction handling
    # audit record
    # notification
    # HTTP error mapping
    # response construction
    ...
~~~

The problem is not simply that the function has many lines. The deeper problem is that it has **multiple reasons to change**.

For example:

- Changing the URL or status code changes HTTP handling.
- Changing a pricing rule changes business logic.
- Replacing in-memory storage with PostgreSQL changes data access.

When unrelated changes affect the same function, development becomes risky.

---

## 🧭 First Principle: Separate Responsibilities

For this topic, we will divide the application into three parts:

| Part | Main question |
|---|---|
| Router | How does this operation appear over HTTP? |
| Service | What business action should the application perform? |
| Repository | How is the required data stored and retrieved? |

The request flows in one direction:

~~~text
HTTP request
    ↓
Router
    ↓
Service
    ↓
Repository
    ↓
Storage
~~~

The result returns in the opposite direction:

~~~text
Storage result
    ↓
Repository
    ↓
Service
    ↓
Router
    ↓
HTTP response
~~~

All three parts can still run inside the same FastAPI process. Separating responsibilities does **not** mean creating three microservices.

---

## 🌐 1. Router — The HTTP Boundary

The router is where the outside HTTP world enters the application.

It should understand HTTP concepts such as:

- URL paths
- HTTP methods
- Path, query, header, and body inputs
- Request and response schemas
- HTTP status codes
- Authentication dependencies
- Converting application outcomes into HTTP responses

For example:

~~~python
@router.post(
    "/products",
    response_model=ProductResponse,
    status_code=201,
)
def create_product(
    product: ProductCreate,
) -> ProductResponse:
    try:
        return product_service.create_product(
            name=product.name,
            sku=product.sku,
            price=product.price,
        )
    except DuplicateSkuError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error
~~~

The router does not decide how duplicate SKUs are detected. It asks the service to perform the use case.

The router does decide that a duplicate-SKU business failure should become an HTTP <code>409 Conflict</code> response.

A useful rule is:

> The router translates between HTTP and the application.

### What should normally stay out of the router?

Avoid placing these directly in a route function once the application has grown:

- Database queries
- Pricing calculations
- Multi-step business workflows
- Decisions about whether an operation is allowed
- Calls to several repositories
- Retry or transaction rules

The goal is not to make the router empty. Its meaningful responsibility is the HTTP contract.

---

## 🧠 2. Service — The Business Use Case

A service represents an application action such as:

- Create a product
- Reserve stock
- Cancel an order
- Approve a refund

In this topic, “service” means a Python class or function inside the application. It does not mean a separately deployed microservice.

Our product service might look like this:

~~~python
class DuplicateSkuError(Exception):
    pass


class ProductService:
    def __init__(self, product_repository):
        self.product_repository = product_repository

    def create_product(
        self,
        name: str,
        sku: str,
        price: float,
    ) -> dict:
        existing_product = self.product_repository.get_by_sku(sku)

        if existing_product is not None:
            raise DuplicateSkuError(
                f"Product with SKU {sku} already exists"
            )

        return self.product_repository.add(
            name=name,
            sku=sku,
            price=price,
        )
~~~

The service contains the rule:

> Two products cannot be created with the same SKU.

The service does not raise <code>HTTPException</code>. A duplicate SKU is a business problem, not inherently an HTTP problem.

The same service may later be called from:

- A REST endpoint
- A GraphQL mutation
- A background worker
- A command-line tool
- A test

If the service raised HTTP-specific exceptions, all those callers would become coupled to HTTP.

A useful rule is:

> The service decides what the application should do, without deciding how that result is represented over HTTP.

### Is every helper function a service?

No. A service should usually represent a meaningful use case or business operation.

A class containing only pass-through methods adds little value:

~~~python
class ProductService:
    def get_product(self, product_id):
        return repository.get_product(product_id)
~~~

This may become useful when rules or orchestration appear, but adding layers mechanically can create unnecessary code.

---

## 🗄️ 3. Repository — The Storage Boundary

In this topic, “repository” does not mean a GitHub repository.

A repository is application code responsible for storing and retrieving data.

For the first example, storage remains in memory:

~~~python
class ProductRepository:
    def __init__(self):
        self.products: list[dict] = []
        self.next_id = 1

    def get_by_sku(self, sku: str) -> dict | None:
        for product in self.products:
            if product["sku"] == sku:
                return product

        return None

    def add(
        self,
        name: str,
        sku: str,
        price: float,
    ) -> dict:
        product = {
            "id": self.next_id,
            "name": name,
            "sku": sku,
            "price": price,
        }

        self.next_id += 1
        self.products.append(product)
        return product
~~~

The service does not need to know whether the repository uses:

- An in-memory list
- PostgreSQL
- Another service
- A test double

For now, the repository answers storage-oriented questions:

- Find a product by SKU
- Add a product
- Find a product by ID
- List stored products

A useful rule is:

> The repository knows how to access data, but it should not decide business policy.

For example, the repository can report that a product with the SKU already exists. The service decides that the new product must therefore be rejected.

---

## 📏 Boundary Rules to Keep

The dependency direction should remain simple:

```text
Router → Service → Repository → Storage
```

A lower-level component should not import a higher-level component. For example, the repository should not import FastAPI or raise `HTTPException`. This keeps the data-access code usable from HTTP handlers, workers, scripts, and tests.

For this first lesson, the router may construct the in-memory repository and service directly so the wiring is visible. In a larger application, that construction belongs in a composition root or dependency provider; the next FastAPI architecture topic will build on this idea.

## ✅ Part 1 Checkpoint

Before moving to Part 2, you should be able to explain:

1. What belongs to the HTTP boundary?
2. What business decision belongs to the service?
3. What storage detail belongs to the repository?
4. Why should dependencies point in one direction?

