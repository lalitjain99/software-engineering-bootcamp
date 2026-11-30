# Topic 16 Hands-On Observations — Stage 6

## Run information

- Date: 30-Nov-2026
- Python version: 3.14.4
- Command used: `python -m pytest tests -v`
- Project path: `modules\\01_Backend_Engineering\\16_API_Versioning_And_Compatibility\\Hands_On\\Stage_6`
- Test result: **14 passed**

Stage 6 implements the contract phase of the expand-and-contract pattern. After the Stage 5 backfill, the v2 response schema now requires `discount_percentage`.

## Contract implementation

The v2 schema defines:

```python
discount_percentage: float
```

The field is no longer optional. A v2 response cannot be serialized successfully unless the source product contains a numeric discount value.

The backfilled repository data contains:

- Product 101 with `discount_percentage: 0`
- Product 102 with `discount_percentage: 20`
- Product 103 with `discount_percentage: 0`

All three records therefore satisfy the required v2 contract.

## Test observations

The Stage 6 contract tests verify:

- Backfilled product data validates successfully against the required v2 schema.
- Product 101 receives and validates the default value `0`.
- Product 102 preserves and validates its existing value `20`.
- Product 103 receives and validates the default value `0`.
- A product missing `discount_percentage` before backfill raises Pydantic `ValidationError`.
- Existing compatibility, routing, expand-phase, and deprecation-header tests remain green.

The complete Stage 6 suite contains 14 tests, and all 14 passed.

## Important design observations

### Why the field becomes required only after backfill

Making the field required before existing records are populated would cause response-validation failures for old data. The expand and backfill phases ensure that application responses can provide the field before the contract is tightened.

### What the contract phase guarantees

The required schema turns data completeness into an enforced application contract. If a repository or migration accidentally returns a product without the field, the error is detected immediately instead of silently returning an incomplete v2 response.

### Why v1 remains unchanged

The v1 response still exposes only:

- `id`
- `name`
- `price`

The new required field applies only to v2. Existing v1 clients therefore continue to receive the original response shape.

### Why earlier tests failed

The Stage 6 schema correctly rejected old test fixtures that did not include `discount_percentage`. Updating those v2 fixtures to represent post-backfill data restored compatibility while preserving the required contract.

### Operational caution

In a real database migration, the contract step should be applied only after verifying that every relevant record has been backfilled and every running application version is compatible. The schema change should be monitored for validation errors during rollout.

## Questions

### 1. What is the contract phase?

The contract phase removes temporary compatibility behavior after the new schema is fully populated and all application instances support it.

### 2. Why did Stage 6 require updating existing v2 tests?

The old tests represented pre-backfill records. Once the field became required, every v2 fixture needed to include a valid discount value.

### 3. What happens when a required field is missing?

Pydantic raises a validation error. In a FastAPI response model, this becomes a response-validation failure and indicates an application or data-contract defect.

### 4. Why can v1 continue unchanged?

API versioning isolates the new contract. V2 can require the new field while v1 continues to preserve its older response schema.

### 5. Is this a real database migration?

No. This lab simulates the expand, backfill, and contract behavior using an in-memory repository. A production implementation would use versioned schema migrations, batched backfills, deployment sequencing, and monitoring.

## Stage 6 checklist

- [x] Create a separate Stage 6 for the contract phase
- [x] Make `discount_percentage` required in the v2 schema
- [x] Preserve the numeric `float` type
- [x] Verify backfilled products satisfy the required schema
- [x] Verify missing pre-backfill data is rejected
- [x] Update v2 test fixtures for the post-backfill contract
- [x] Preserve the v1 response contract
- [x] Run the complete Stage 6 suite
- [x] All 14 tests passed

> Stage 6 completes the contract phase for this lab. The versioned API now demonstrates expand, backfill, and contract behavior while preserving the legacy v1 contract.
