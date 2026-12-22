# Topic 08 — Part 2: Implementation, Validation, and Testing

Part 1 defined the boundaries. This part applies them to a complete product-creation flow, then examines validation, error translation, file organization, and testing.

### 📦 Request and response schemas

~~~python
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price: float = Field(gt=0)


class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    price: float
~~~

These schemas define the HTTP request and response shapes.

### 🗄️ Repository

~~~python
class ProductRepository:
    def __init__(self):
        self.products: list[dict] = []
        self.next_id = 1

    def get_by_sku(self, sku: str) -> dict | None:
        return next(
            (
                product
                for product in self.products
                if product["sku"] == sku
            ),
            None,
        )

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

### 🧠 Service

~~~python
class DuplicateSkuError(Exception):
    pass


class ProductService:
    def __init__(
        self,
        product_repository: ProductRepository,
    ):
        self.product_repository = product_repository

    def create_product(
        self,
        name: str,
        sku: str,
        price: float,
    ) -> dict:
        if self.product_repository.get_by_sku(sku):
            raise DuplicateSkuError(
                f"Product with SKU {sku} already exists"
            )

        return self.product_repository.add(
            name=name,
            sku=sku,
            price=price,
        )
~~~

### 🌐 Router

~~~python
from fastapi import APIRouter, HTTPException


router = APIRouter(prefix="/products", tags=["products"])

product_repository = ProductRepository()
product_service = ProductService(product_repository)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=201,
)
def create_product(
    product: ProductCreate,
) -> ProductResponse:
    try:
        created_product = product_service.create_product(
            name=product.name,
            sku=product.sku,
            price=product.price,
        )
    except DuplicateSkuError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    return ProductResponse(**created_product)
~~~

### 🚀 Application entry point

~~~python
from fastapi import FastAPI

from app.routers.products import router as product_router


app = FastAPI()
app.include_router(product_router)
~~~

The complete journey is now:

1. FastAPI matches <code>POST /products</code>.
2. Pydantic validates the request body.
3. The router passes the required values to <code>ProductService</code>.
4. The service checks the duplicate-SKU business rule.
5. The service asks <code>ProductRepository</code> to store the product.
6. The repository returns the stored product.
7. The service returns the use-case result.
8. The router converts it into the response schema.
9. FastAPI sends <code>201 Created</code> with JSON.

---

## 🔍 Where Should Validation Live?

“Validation” is not one single activity. Place it according to what is being checked.

| Validation type | Example | Natural location |
|---|---|---|
| Request structure | <code>price</code> must be a number | Pydantic schema / HTTP boundary |
| Basic field constraint | <code>price</code> must be greater than zero | Pydantic schema when it is part of the API contract |
| Business rule | SKU must be unique | Service |
| Authorization rule | Only a manager may approve a refund | Service or authorization policy invoked by it |
| Storage constraint | Database unique index on SKU | Database, handled through repository/data-access code |

Some important rules should be enforced in more than one place for different reasons.

For example:

- The service checks duplicate SKU to return a meaningful business outcome.
- The database later needs a unique constraint to prevent a race condition between simultaneous requests.

The application check improves the response. The database constraint protects the data.

---

## ⚠️ Error Flow Between the Parts

Errors should also cross boundaries deliberately.

For a duplicate SKU:

~~~text
Repository finds existing SKU
          ↓
Service raises DuplicateSkuError
          ↓
Router maps it to HTTP 409
          ↓
Client receives Conflict response
~~~

Why not raise <code>HTTPException</code> from the repository?

Because the repository's job is data access. It should not decide whether a storage outcome becomes HTTP <code>404</code>, <code>409</code>, a skipped background job, or something else.

This separation becomes valuable when the same business action has multiple entry points.

---

## 🗂️ Suggested File Structure

A small, understandable first structure is:

~~~text
app/
├── main.py
├── schemas.py
├── exceptions.py
├── repositories/
│   └── products.py
├── services/
│   └── products.py
└── routers/
    └── products.py
~~~

Responsibilities:

| File | Responsibility |
|---|---|
| <code>main.py</code> | Create FastAPI and include routers |
| <code>schemas.py</code> | HTTP request and response models |
| <code>exceptions.py</code> | Application-specific exceptions |
| <code>routers/products.py</code> | Product HTTP contract |
| <code>services/products.py</code> | Product use cases and business rules |
| <code>repositories/products.py</code> | Product storage access |

This is a learning structure, not a universal production standard.

A large application may organize files by feature instead:

~~~text
app/
└── products/
    ├── router.py
    ├── schemas.py
    ├── service.py
    ├── repository.py
    └── exceptions.py
~~~

Organization by technical layer and organization by feature can both work. Consistent ownership and dependency direction matter more than the folder names.

---

## 🧪 Why This Structure Helps Testing

With an all-in-one endpoint, testing a duplicate SKU may require making an HTTP request and preparing the complete application.

With a separated service, the business rule can be tested directly:

~~~python
def test_duplicate_sku_is_rejected():
    repository = ProductRepository()
    service = ProductService(repository)

    service.create_product(
        name="Keyboard",
        sku="KEY-101",
        price=2500,
    )

    with pytest.raises(DuplicateSkuError):
        service.create_product(
            name="Another Keyboard",
            sku="KEY-101",
            price=3000,
        )
~~~

Different tests can focus on different responsibilities:

| Test | Main concern |
|---|---|
| Router/API test | Path, status code, validation, and response body |
| Service test | Business decisions and workflows |
| Repository test | Storage queries and persistence behaviour |

This does not mean every method needs a mocked unit test. Use the separation to make important behaviour easier to test.

---

## 📊 What Has Actually Improved?

### Before

~~~text
Route function
├── understands HTTP
├── contains business decisions
└── manipulates storage
~~~

### After

~~~text
Router
└── translates HTTP

Service
└── performs the business use case

Repository
└── accesses storage
~~~

Benefits include:

- A database change does not require rewriting the HTTP contract.
- A status-code change does not require changing business rules.
- Business logic can be tested without starting the API.
- The same use case can support another entry point.
- Code review becomes easier because responsibilities are clearer.
- Ownership boundaries become more visible as the team grows.

---

## 🚫 What This Separation Does Not Guarantee

Creating three folders does not automatically produce good architecture.

Problems can still occur if:

- The router continues to contain all business logic.
- The service merely forwards every call without adding meaning.
- The repository contains pricing or authorization rules.
- Every tiny operation gets several unnecessary classes.
- Modules import each other in both directions.
- Exceptions leak from the database directly to API clients.
- The code is split into files but responsibilities remain mixed.

The goal is separation of decisions, not a particular number of files.

---

## 🧭 Technical Lead Decision Guide

Before introducing or changing layers, ask:

1. What responsibility is making this endpoint difficult to change?
2. Which business rules need testing without HTTP?
3. Is data access repeated across use cases?
4. Will another entry point reuse the same operation?
5. Which failures are business outcomes, and which are infrastructure failures?
6. Can the team understand and consistently follow the proposed structure?
7. Does the added abstraction solve a present problem or only a hypothetical future problem?

A useful starting principle is:

> Keep simple code together until it contains responsibilities that change for different reasons. Then separate those responsibilities at clear boundaries.

---

## ⚠️ Common Mistakes

### “Every endpoint needs three classes”

Small read-only or trivial endpoints may not require every layer. Introduce structure where it clarifies real responsibilities.

### “The service is another deployed service”

In this topic, the service is ordinary Python application code. It runs in the same process as FastAPI.

### “Repository means GitHub repository”

Here, repository means a data-access abstraction.

### “The router should contain no logic”

The router still handles HTTP-specific decisions: inputs, outputs, status codes, dependencies, and error translation.

### “Pydantic validation replaces business validation”

Pydantic can validate structure and field constraints. It does not know whether a SKU already exists or whether a user may approve a refund.

### “The database can be added later without affecting design”

A repository can reduce the spread of database code, but transactions, concurrency, constraints, and failure handling still require deliberate design.

### “More layers always mean better architecture”

Every layer has a learning and maintenance cost. Use the smallest structure that makes responsibilities clear.

---

## ✅ Check Your Understanding

1. What three responsibilities were mixed inside the original endpoint?
2. Which part should know about HTTP status codes?
3. Which part should decide whether duplicate SKUs are allowed?
4. Which part should know how products are stored?
5. Why should a service normally avoid raising <code>HTTPException</code>?
6. Is a service layer the same as a separately deployed microservice?
7. Where should request-shape validation and business-rule validation live?
8. Why might both the service and database enforce SKU uniqueness?
9. How does separation make testing easier?
10. When would adding a repository or service layer be unnecessary?

---

## 🛑 Intentional Stop Point

This first lesson does not yet introduce:

- A real database or ORM
- Database sessions and transactions
- Abstract repository interfaces
- Dependency inversion
- Domain entities
- Unit of Work
- Event publishing
- Async repositories
- Separate microservices

Those ideas should be introduced only when the application develops the problem that requires them.

## ➡️ Next Step

Read this note with one question in mind:

> Which responsibility is making the endpoint change?

This chapter is complete when you can trace one request through the router, service, repository, and storage, and explain which layer owns each decision.

Next, begin Topic 09: replace the in-memory repository with persistent storage while keeping the router and business use cases stable.
